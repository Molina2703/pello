"""ParcelProof data through real core normalization and isolated SQLite restart."""
import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from athis_autopilot.product_planning import ProductPlanningCore,RequirementAnalysis,validate_planning_input
from athis_autopilot.planning_contracts import ArchitectureProposal,FunctionalIncrements,IncrementContracts,validate_architecture,validate_increments,validate_contracts
from tests.test_product_planning import FakeBackend,CAPABILITIES
ROOT=Path(__file__).resolve().parents[2]
class ParcelBackend(FakeBackend):
    def run(self,**kw):
        result=super().run(**kw)
        if kw['role']=='planner':
            raw=json.loads(json.loads((ROOT/'runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json').read_text(encoding='utf8'))['final_response'])
            candidate=json.loads((ROOT/'evaluations/m2_1/candidate.json').read_text(encoding='utf8'))
            source=json.loads((kw['out_dir']/'input.json').read_text(encoding='utf8'))['source_segments']
            behaviors=[]
            for old,new,rel,target in [('R19','R36','decomposition','W04'),('R32','R37','source_related','W05')]:
                item=copy.deepcopy(next(x for x in raw['requirements'] if x['draft_id']==old)); link=next(x for x in candidate['lineage'] if x['target']==target)
                item.update(draft_id=new,normalized=link['local_text'],depends_on=[],external_dependencies=[],external_effects=[],authorization_required=False)
                raw['requirements'].append(item); segment=next(x for x in source if x['source_id']==item['source_ids'][0])
                behaviors.append({'behavior_draft_id':new,'relationship':rel,'provenance_draft_ids':[old],'obligations':[{'source_id':segment['source_id'],'quote':segment['text']}]})
            raw['behavior_lineage']={'schema_version':1,'behaviors':behaviors}
            result['final_response']=RequirementAnalysis.model_validate(raw).model_dump_json()
        return result
class ParcelPersistence(unittest.TestCase):
    def test_core_persistence_and_fresh_process(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'runtime'; core=ProductPlanningCore(root,backend=ParcelBackend(),capabilities=CAPABILITIES)
            core.create_project(ROOT/'evidence/phase3c3/heldout-i-spec.md',project_id='parcel',max_turns=4)
            before=core.understand('parcel'); core.review_analysis('parcel')
            with core.db() as cx: saved=cx.execute('SELECT analysis_json FROM pello_product_analysis_history WHERE project_id=?',('parcel',)).fetchone()[0]
            code='import json,sys; from pathlib import Path; from athis_autopilot.product_planning import ProductPlanningCore; print(json.dumps(ProductPlanningCore(Path(sys.argv[1])).planner_input("parcel"),ensure_ascii=True))'
            proc=subprocess.run([sys.executable,'-B','-c',code,str(root)],cwd=ROOT,text=True,encoding='utf8',capture_output=True,check=True)
            after=json.loads(proc.stdout); self.assertEqual(after['requirements'],before); self.assertEqual(json.loads(saved),before); self.assertFalse(after['execution_authorized'])
            candidate=json.loads((ROOT/'evaluations/m2_1/candidate.json').read_text(encoding='utf8'))
            analysis=validate_planning_input(after['requirements']); graph=ArchitectureProposal.model_validate(candidate['architecture'])
            inc=FunctionalIncrements.model_validate(candidate['increments']); contracts=IncrementContracts.model_validate(candidate['contracts'])
            validate_increments(inc,graph,analysis); validate_contracts(contracts,inc,graph,analysis)
            nodes={x.task_id:x for x in graph.nodes}
            self.assertEqual(nodes['W04'].depends_on,['W01','W02','W03'])
            self.assertEqual(nodes['W05'].depends_on,['W04'])
            self.assertEqual(nodes['W06'].depends_on,['W03','W04'])
            self.assertEqual(nodes['W07'].depends_on,['W05']); self.assertEqual(nodes['W08'].depends_on,['W05','W07'])
            for missing in ('W01','W02','W03'):
                state=validate_architecture(graph,analysis,completed=[x for x in ('W01','W02','W03') if x!=missing])
                self.assertIn('dependency:'+missing,state['blockers']['W04'])
            g=validate_architecture(graph,analysis,completed=['W01','W02','W03'])
            self.assertIn('dependency:W04',g['blockers']['W05'])
            self.assertIn('specification:ISS-f1ee3142ec14',g['blockers']['W04'])
            self.assertIn('specification:ISS-bf95e4f6bde7',g['blockers']['W05'])
            g2=validate_architecture(graph,analysis,completed=['W01','W02','W03','W04'])
            self.assertIn('specification:ISS-bf95e4f6bde7',g2['blockers']['W05'])
            for n in ('W07','W08'):
                self.assertIn('authorization',g2['blockers'][n])
                for resource in ('cadastral_agency_endpoint','cadastral_agency_account','cadastral_agency_credentials','cadastral_agency_firm_permissions'):
                    self.assertIn('resource:'+resource,g2['blockers'][n])
                for issue in ('ISS-69a8509a76a6','ISS-34ee2e748ce4'):
                    self.assertIn('specification:'+issue,g2['blockers'][n])
            self.assertIn('dependency:W05',g2['blockers']['W08']); self.assertIn('dependency:W07',g2['blockers']['W08'])
            flipped=copy.deepcopy(before)
            for req in flipped['requirements']:
                if req['origin']=='customer_requirement': req['approved_by_customer']=not req['approved_by_customer']
            comparison=validate_architecture(graph,validate_planning_input(flipped),completed=['W01','W02','W03','W04'])
            self.assertEqual(comparison['blockers'],g2['blockers']); self.assertFalse(comparison['execution_authorized'])
            self.assertEqual({x.relationship for x in analysis.behavior_lineage.behaviors},{'decomposition','source_related'})
            missing=copy.deepcopy(before); del missing['behavior_lineage']
            with self.assertRaises(ValueError): validate_planning_input(missing)
            missing=copy.deepcopy(before)
            for req in missing['requirements']: req.pop('behavior_lineage_version',None)
            with self.assertRaises(ValueError): validate_planning_input(missing)

if __name__=='__main__': unittest.main()
