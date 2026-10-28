"""Offline integration probes; fake Planner data only, real ProductPlanningCore SQLite writes/reload."""
import copy, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore, RequirementAnalysis, normalize_analysis, validate_planning_input, MarkdownSource
from athis_autopilot.planning_contracts import ArchitectureProposal, validate_architecture
from tests.test_product_planning import FakeBackend, CAPABILITIES, complete_analysis
from evaluations.m2_2.test_lineage import BehavioralLineageChecks

ROOT=Path(__file__).resolve().parents[2]
class LineageBackend(FakeBackend):
    def run(self, **kw):
        result=super().run(**kw)
        if kw['role']=='planner':
            payload=json.loads((kw['out_dir']/'input.json').read_text(encoding='utf8'))
            raw=complete_analysis(payload)
            item=copy.deepcopy(raw['requirements'][1]); item.update(draft_id='R7',normalized='Record a local vendor outcome.',category='functional',depends_on=[],external_dependencies=[],external_effects=[])
            raw['requirements'].append(item)
            source=next(s for s in payload['source_segments'] if s['source_id']==item['source_ids'][0])
            raw['behavior_lineage']={'schema_version':1,'behaviors':[{'behavior_draft_id':'R7','relationship':'source_related','provenance_draft_ids':['R2'],'obligations':[{'source_id':source['source_id'],'quote':source['text']}]}]}
            result['final_response']=RequirementAnalysis.model_validate(raw).model_dump_json()
        return result

class IntegrationTests(unittest.TestCase):
    def test_adversarial_and_direct_issue(self):
        t=BehavioralLineageChecks(); t.setUp()
        raw=copy.deepcopy(t.raw); raw['behavior_lineage']['behaviors'][0]['obligations'][0]['quote']=' '
        with self.assertRaises(ValueError): t.normalize(raw)
        raw=copy.deepcopy(t.raw); issue=copy.deepcopy(raw['issues'][0]); issue.update(issue_id='I3',description='A separate local evidence question.',affected_draft_ids=['R7'])
        raw['issues'].append(issue); a=t.normalize(raw); b=a.behavior_lineage.behaviors[0]
        direct=next(x for x in a.issues if x.description=='A separate local evidence question.')
        self.assertIn(b.behavior_requirement_id,direct.affected_requirement_ids)
        self.assertNotIn(direct.issue_id,b.inherited_blocking_issue_ids)
        validate_planning_input(a.model_dump())
        payload=a.model_dump(); payload['issues']=[x for x in payload['issues'] if x['issue_id'] not in b.inherited_blocking_issue_ids]
        with self.assertRaises(ValueError): validate_planning_input(payload)
    def test_versions_and_partial_migration(self):
        t=BehavioralLineageChecks(); t.setUp()
        for bad in (True, 1.0, 2):
            raw=copy.deepcopy(t.raw); raw['behavior_lineage']['schema_version']=bad
            with self.subTest(version=bad), self.assertRaises(ValueError): t.normalize(raw)
        no_gate=copy.deepcopy(t.raw); no_gate['issues'][0]['severity']='non_blocking'
        with self.assertRaises(ValueError): t.normalize(no_gate)
        a=t.normalize().model_dump(mode='json')
        for action in ('lineage','marker','null','marker_bool'):
            b=copy.deepcopy(a)
            if action=='lineage': del b['behavior_lineage']
            elif action=='marker':
                for req in b['requirements']: req.pop('behavior_lineage_version',None)
            elif action=='null': b['behavior_lineage']=None
            else:
                for req in b['requirements']:
                    if 'behavior_lineage_version' in req: req['behavior_lineage_version']=True
            with self.subTest(action=action), self.assertRaises(ValueError): validate_planning_input(b)
    def test_legacy_reader_fails_closed_and_historical_input_unchanged(self):
        import types
        source=subprocess.run(['git','show','35c4902999328a589b65ec82fd94b384eb890b89:Pello/athis_autopilot/product_planning.py'],cwd=ROOT,capture_output=True,text=True,encoding='utf8',check=True).stdout
        module=types.ModuleType('athis_autopilot._m21_legacy'); module.__package__='athis_autopilot'; sys.modules[module.__name__]=module
        exec(compile(source,'m21-product-planning.py','exec'),module.__dict__); module.AcceptedAnalysis.model_rebuild(_types_namespace=module.__dict__)
        t=BehavioralLineageChecks(); t.setUp(); new=t.normalize().model_dump(mode='json')
        with self.assertRaises(ValueError): module.AcceptedAnalysis.model_validate(new)
        plan=json.loads((ROOT/'evidence/phase3c3/heldout-i-plan.json').read_text(encoding='utf8'))['plan']
        old=plan['requirements']; legacy=validate_planning_input(old)
        self.assertEqual(legacy.model_dump(mode='json'),old)
        old_graph=ArchitectureProposal.model_validate(plan['stages']['architecture']['proposal'])
        baseline=validate_architecture(old_graph,legacy,completed=['W01','W02','W03'])
        self.assertIn('specification:ISS-f1ee3142ec14',baseline['blockers']['W04'])
        self.assertIn('specification:ISS-bf95e4f6bde7',baseline['blockers']['W05'])
    def test_actual_sqlite_restart_and_legacy(self):
        for with_lineage in (False,True):
            with self.subTest(lineage=with_lineage), tempfile.TemporaryDirectory() as td:
                root=Path(td)/'runtime'; spec=Path(td)/'spec.md'
                spec.write_text('# Request\n\nCapture requests.\n\nVendor access is missing.\n\nDo not refund.\n\nAuthorization is required.\n',encoding='utf8')
                backend=LineageBackend() if with_lineage else FakeBackend()
                core=ProductPlanningCore(root,backend=backend,capabilities=CAPABILITIES)
                core.create_project(spec,project_id='case',max_turns=4)
                before=core.understand('case'); core.review_analysis('case')
                with core.db() as cx:
                    stored=cx.execute('SELECT analysis_json FROM pello_product_analysis_history WHERE project_id=?',('case',)).fetchone()[0]
                    version=cx.execute('SELECT analysis FROM pello_product_versions WHERE project_id=?',('case',)).fetchone()[0]
                self.assertEqual(stored,version); self.assertEqual(json.loads(stored),before)
                code=('import json,sys; from pathlib import Path; from athis_autopilot.product_planning import ProductPlanningCore; '
                      'c=ProductPlanningCore(Path(sys.argv[1])); print(json.dumps(c.planner_input("case"),ensure_ascii=False))')
                proc=subprocess.run([sys.executable,'-B','-c',code,str(root)],cwd=ROOT,text=True,encoding='utf8',capture_output=True,check=True)
                after=json.loads(proc.stdout)
                self.assertEqual(after['requirements'],before); self.assertFalse(after['execution_authorized'])
                self.assertEqual('behavior_lineage' in before,with_lineage)
                with core.db() as cx: self.assertEqual(cx.execute('SELECT analysis_json FROM pello_product_analysis_history WHERE project_id=?',('case',)).fetchone()[0],stored)
    def test_original_parcelproof_is_conservatively_blocked(self):
        raw=json.loads(json.loads((ROOT/'runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json').read_text(encoding='utf8'))['final_response'])
        candidate=json.loads((ROOT/'evaluations/m2_1/candidate.json').read_text(encoding='utf8'))
        historical=candidate['analysis']; segments=[__import__('athis_autopilot.product_planning',fromlist=['SourceSegment']).SourceSegment.model_validate(x) for x in historical['source_segments']]
        rows=[]
        for old,new,rel,target in [('R19','R36','decomposition','W04'),('R32','R37','source_related','W05')]:
            p=next(x for x in raw['requirements'] if x['draft_id']==old); local=copy.deepcopy(p)
            link=next(x for x in candidate['lineage'] if x['target']==target)
            local.update(draft_id=new,normalized=link['local_text'],depends_on=[],external_dependencies=[],external_effects=[],authorization_required=False)
            raw['requirements'].append(local)
            segment=next(x for x in segments if x.source_id==local['source_ids'][0])
            rows.append({'behavior_draft_id':new,'relationship':rel,'provenance_draft_ids':[old],'obligations':[{'source_id':segment.source_id,'quote':segment.text}]})
        raw['behavior_lineage']={'schema_version':1,'behaviors':rows}
        analysis=normalize_analysis(RequirementAnalysis.model_validate(raw),segments,historical['source_hash'])
        graph=ArchitectureProposal.model_validate(candidate['architecture'])
        g=validate_architecture(graph,analysis,completed=['W01','W02','W03'])
        self.assertIn('specification:ISS-f1ee3142ec14',g['blockers']['W04'])
        self.assertIn('specification:ISS-bf95e4f6bde7',g['blockers']['W05'])
        g5=validate_architecture(graph,analysis,completed=['W01','W02','W03','W04'])
        self.assertIn('specification:ISS-f1ee3142ec14',g5['blockers']['W06'])
        for task in ('W07','W08'):
            self.assertIn('authorization',g5['blockers'][task])
            self.assertIn('specification:ISS-69a8509a76a6',g5['blockers'][task])
            self.assertIn('specification:ISS-34ee2e748ce4',g5['blockers'][task])
        self.assertIn('specification:ISS-bf95e4f6bde7',g5['blockers']['W08'])
        self.assertFalse(g5['execution_authorized'])

if __name__=='__main__': unittest.main()
