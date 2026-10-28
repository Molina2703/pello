"""M2.3 acceptance: fixed before production implementation; all completions synthetic."""
import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from athis_autopilot.issue_scope import OfflineScopeReview,OfflineScopeWitness
from athis_autopilot.product_planning import AcceptedAnalysis,ProductPlanningCore,RequirementAnalysis,normalize_analysis,MarkdownSource
from athis_autopilot.planning_contracts import (ArchitectureProposal,FunctionalIncrements,IncrementContracts,
    validate_architecture,validate_increments,validate_contracts,manifest_from_contracts)
from athis_autopilot.pipeline import IncrementalPipeline
from athis_autopilot.engines import CodexBlocked
from evaluations.m2_3.fixture_support import ROOT,PHASE,digest,parcel,decision,register
from tests.test_product_planning import FakeBackend,CAPABILITIES,complete_analysis
from tests.test_planning_graph import proposal

class ScopeAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(prefix='pello_m23_')
        cls.core,cls.payload,cls.stages=parcel(Path(cls.tmp.name)/'runtime')
        cls.a=AcceptedAnalysis.model_validate(cls.payload['requirements'])
        cls.g=ArchitectureProposal.model_validate(cls.stages['architecture']['proposal'])
        cls.i=FunctionalIncrements.model_validate(cls.stages['increments']['proposal'])
        cls.c=IncrementContracts.model_validate(cls.stages['contracts']['proposal'])
        cls.d=decision(cls.payload,cls.g.model_dump(mode='json'))
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def context(self,decisions=None,role='reviewer'):
        w=register(self.core,self.payload,self.stages,decisions or [self.d],role=role)
        return OfflineScopeReview(self.core.root,'parcel',OfflineScopeWitness(**w)),w
    def graph(self,scope=None,completed=('W01','W02','W03'),a=None,g=None):
        return validate_architecture(g or self.g,a or self.a,completed=completed,offline_scope=scope)
    def test_A_baseline_and_raw_json_not_authority(self):
        b=self.graph();self.assertIn('specification:ISS-f1ee3142ec14',b['blockers']['W04'])
        with self.assertRaises(ValueError): self.graph({'reviewed':True,'decisions':[self.d]})
        data=self.a.model_dump(mode='json');data['scope_decisions']=[self.d]
        with self.assertRaises(ValueError): AcceptedAnalysis.model_validate(data)
    def test_C_D_E_all_consumers_and_commercial_integrity(self):
        before=self.a.model_dump_json();scope,_=self.context()
        for missing in ('W01','W02','W03'):
            state=self.graph(scope,completed=tuple(x for x in ('W01','W02','W03') if x!=missing))
            self.assertNotIn('specification:ISS-f1ee3142ec14',state['blockers']['W04'])
            self.assertIn('dependency:'+missing,state['blockers']['W04']);self.assertNotIn('W04',state['ready'])
        state=self.graph(scope);self.assertIn('W04',state['ready']);self.assertEqual(state['blockers']['W04'],[])
        self.assertFalse(state['execution_authorized']);self.assertEqual(state['scope_mode'],'isolated_offline_scope')
        self.assertIn('specification:ISS-f1ee3142ec14',state['original_blockers']['W04'])
        inc=validate_increments(self.i,self.g,self.a,completed=['W01','W02','W03'],offline_scope=scope)
        self.assertEqual(inc['states']['W04'],'ready')
        contract=validate_contracts(self.c,self.i,self.g,self.a,completed=['W01','W02','W03'],offline_scope=scope)
        self.assertIn('W04',contract['readiness']['ready'])
        manifest=manifest_from_contracts(self.c,self.i,self.g,self.a,offline_scope=scope)
        self.assertEqual(manifest.execution_mode,'isolated_offline_scope')
        inspect=IncrementalPipeline.inspect_planned_manifest(manifest,completed=['W01','W02','W03'])
        self.assertIn('W04',inspect['ready']);self.assertFalse(inspect['execution_authorized'])
        plan=self.core._compile_product_plan(self.payload,self.stages,{},offline_scope=scope)
        self.assertFalse(plan['execution_authorized']);self.assertEqual(plan['manifest']['execution_mode'],'isolated_offline_scope')
        self.assertEqual(next(x for x in plan['manifest']['increments'] if x['task_id']=='W04')['planning_blockers'],[])
        self.assertEqual(self.a.model_dump_json(),before)
        ids={x.requirement_id for x in self.a.requirements}
        self.assertTrue({'REQ-81260edf4501','REQ-a1663f1f646d','REQ-abbdba73eef5','REQ-ac41f72c9167'}<=ids)
        claims=next(x.normalized for x in self.a.requirements if x.requirement_id=='REQ-81260edf4501')
        self.assertIn('A–B',claims);self.assertIn('C–D',claims)
    def test_F_G_H_L_untouched_gates_and_approval(self):
        scope,_=self.context();state=self.graph(scope)
        self.assertIn('specification:ISS-f1ee3142ec14',state['blockers']['W06'])
        self.assertIn('dependency:W04',state['blockers']['W06'])
        self.assertIn('specification:ISS-bf95e4f6bde7',state['blockers']['W05'])
        for task in ('W07','W08'):
            self.assertIn('authorization',state['blockers'][task])
            for issue in ('ISS-69a8509a76a6','ISS-34ee2e748ce4'):
                self.assertIn('specification:'+issue,state['blockers'][task])
            self.assertEqual(sum(x.startswith('resource:') for x in state['blockers'][task]),4)
        self.assertIn('specification:ISS-bf95e4f6bde7',state['blockers']['W08'])
        self.assertIn('dependency:W05',state['blockers']['W08']);self.assertIn('dependency:W07',state['blockers']['W08'])
        a=self.a.model_copy(deep=True)
        for req in a.requirements:
            if req.origin=='customer_requirement':req.approved_by_customer=not req.approved_by_customer
        with self.assertRaises(ValueError):self.graph(scope,a=a) # whole analysis binding includes approval metadata
        self.assertFalse(self.graph()['execution_authorized'])
    def test_B_I_untrusted_origins_and_malformed_decisions(self):
        for role in ('planner','executor','coder','unknown'):
            with self.subTest(role=role),self.assertRaises(ValueError):self.graph(self.context(role=role)[0])
        for kind in ('no_evidence','unknown_origin','contract','wildcard','digest','parent','behavior','issue','text','citation','revision','source_version','project','target','empty_justification'):
            d=copy.deepcopy(self.d)
            if kind=='no_evidence':d['evidence']=[]
            elif kind=='unknown_origin':d['reviewer_origin']='planner_self_certified'
            elif kind=='contract':d['contract']='issue_scope/2'
            elif kind=='wildcard':d['target_task_id']='*'
            elif kind=='digest':d['analysis_digest']='0'*64
            elif kind=='parent':d['original_requirement_id']='REQ-000000000000'
            elif kind=='behavior':d['behavior_requirement_id']='REQ-000000000000'
            elif kind=='issue':d['issue_id']='ISS-000000000000'
            elif kind=='text':d['behavior_text']='Approve the disputed parcel.'
            elif kind=='citation':d['evidence'][0]['quote']='Invented customer resolution'
            elif kind=='revision':d['analysis_revision']=2
            elif kind=='source_version':d['source_version']=2
            elif kind=='project':d['project_id']='another-project'
            elif kind=='target':d['target_task_id']='W06'
            else:d['justification']=' '
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.graph(self.context([d])[0])
    def test_I_tampering_after_witness_and_conflicts(self):
        for field in ('evidence','node_digest','issue_id','review_ref'):
            scope,_=self.context()
            with self.core.db() as cx:
                row=cx.execute('SELECT response FROM pello_product_operations WHERE project_id=? AND phase=?',('parcel',PHASE)).fetchone()
                response=json.loads(row[0]);d=response['decisions'][0]
                if field=='evidence':d[field][0]['quote']='Other source text'
                else:d[field]='tampered'
                cx.execute('UPDATE pello_product_operations SET response=? WHERE project_id=? AND phase=?',(json.dumps(response),'parcel',PHASE))
            with self.subTest(field=field),self.assertRaises(ValueError):self.graph(scope)
        d=copy.deepcopy(self.d);d['verdict']='APPLIES'
        with self.assertRaises(ValueError):self.graph(self.context([self.d,d])[0])
        for verdict in ('APPLIES','UNCERTAIN'):
            d=copy.deepcopy(self.d);d['verdict']=verdict
            self.assertIn('specification:ISS-f1ee3142ec14',self.graph(self.context([d])[0])['blockers']['W04'])
    def test_I_modified_inputs_stripped_markers_and_replay(self):
        scope,_=self.context()
        for kind in ('objective','dependencies','refs','node_id'):
            g=self.g.model_copy(deep=True);n=next(x for x in g.nodes if x.task_id=='W04')
            if kind=='objective':n.objective+=' Changed'
            elif kind=='dependencies':n.depends_on=['W01','W02']
            elif kind=='refs':n.requirement_ids.append('REQ-a1663f1f646d')
            else:n.task_id='ANOTHER'
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.graph(scope,g=g)
        for kind in ('requirement_text','lineage','markers','all_markers','source'):
            a=self.a.model_dump(mode='json')
            if kind=='requirement_text':a['requirements'][0]['normalized']+=' changed'
            elif kind=='lineage':a.pop('behavior_lineage')
            elif kind in ('markers','all_markers'):
                for r in a['requirements']:r.pop('behavior_lineage_version',None)
                if kind=='all_markers':a.pop('behavior_lineage')
            else:a['source_segments'][0]['text']+=' changed'
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.graph(scope,a=AcceptedAnalysis.model_validate(a))
        with self.assertRaises(ValueError): OfflineScopeReview(ROOT,'parcel',OfflineScopeWitness(**self.context()[1]))
    def test_C_parent_remaining_hit_and_source_related_cannot_release(self):
        g=self.g.model_copy(deep=True);n=next(x for x in g.nodes if x.task_id=='W04');n.requirement_ids.append('REQ-a1663f1f646d')
        d=copy.deepcopy(self.d);d['node_digest']=digest(n.model_dump(mode='json'))
        self.assertIn('specification:ISS-f1ee3142ec14',self.graph(self.context([d])[0],g=g)['blockers']['W04'])
        d=copy.deepcopy(self.d);d.update(original_requirement_id='REQ-ac41f72c9167',behavior_requirement_id='REQ-2504701e6d3a',issue_id='ISS-bf95e4f6bde7',target_task_id='W05')
        n=next(x for x in self.g.nodes if x.task_id=='W05');d['node_digest']=digest(n.model_dump(mode='json'))
        d['behavior_text']=next(x.normalized for x in self.a.requirements if x.requirement_id=='REQ-2504701e6d3a')
        with self.assertRaises(ValueError):self.graph(self.context([d])[0])
    def test_J_fresh_process_and_production_ignores_review(self):
        scope,w=self.context()
        from evaluations.m2_3.replay import reconstruct
        before=reconstruct(self.core.root,'parcel',w)
        path=self.core.root/'external-harness-witness.json';path.write_text(json.dumps(w),encoding='utf8')
        proc=subprocess.run([sys.executable,'-B','-m','evaluations.m2_3.replay',str(self.core.root),'parcel',str(path)],cwd=ROOT,capture_output=True,text=True,encoding='utf8',check=True)
        self.assertEqual(json.loads(proc.stdout),before)
        self.assertIn('W04',before['effective']['ready'])
        prod=self.core._compile_product_plan(self.payload,self.stages,{})
        self.assertIn('specification:ISS-f1ee3142ec14',prod['readiness']['blockers']['W04'])
        self.assertNotIn('execution_mode',prod['manifest'])
    def test_L_offline_manifest_rejected_by_execution(self):
        scope,_=self.context();m=manifest_from_contracts(self.c,self.i,self.g,self.a,offline_scope=scope)
        path=self.core.root/'offline-manifest.json';path.write_text(m.model_dump_json(),encoding='utf8')
        with tempfile.TemporaryDirectory() as td:
            pipeline=IncrementalPipeline(Path(td))
            with self.assertRaises(CodexBlocked):pipeline.create_pipeline(ROOT/'evidence/phase3c3/heldout-i-spec.md',Path(td),path)

class SyntheticGeneralization(unittest.TestCase):
    def test_K_unrelated_local_and_positive_scope(self):
        source='# Product\n\nCollect cases.\n\nRecord a local refusal; send to vendor only after approved evidence.\n\nExclude refunds.\n\nAuthorize messages.\n'
        segments=MarkdownSource.parse(source);raw=complete_analysis({'source_segments':[s.model_dump() for s in segments]})
        raw['requirements'][1]['source_ids']=[segments[2].source_id]
        raw['requirements'][1]['normalized']=segments[2].text
        raw['issues'][0]['source_ids']=[segments[2].source_id]
        parent=copy.deepcopy(raw['requirements'][1]);parent.update(draft_id='R7',normalized='Record a local refusal without sending.',category='functional',depends_on=[],external_dependencies=[],external_effects=[])
        raw['requirements'].append(parent);raw['behavior_lineage']={'schema_version':1,'behaviors':[{'behavior_draft_id':'R7','relationship':'decomposition','provenance_draft_ids':['R2'],'obligations':[{'source_id':segments[2].source_id,'quote':segments[2].text}]}]}
        class Backend(FakeBackend):
            def run(self,**kwargs):
                result=super().run(**kwargs)
                if kwargs['role']=='planner':result['final_response']=RequirementAnalysis.model_validate(raw).model_dump_json()
                return result
        with tempfile.TemporaryDirectory(prefix='pello_m23_synthetic_') as td:
            path=Path(td)/'spec.md';path.write_text(source,encoding='utf8')
            core=ProductPlanningCore(Path(td)/'runtime',backend=Backend(),capabilities=CAPABILITIES)
            core.create_project(path,project_id='parcel');core.understand('parcel');core.review_analysis('parcel');p=core.planner_input('parcel')
            a=AcceptedAnalysis.model_validate(p['requirements']);g=proposal(a);local=a.behavior_lineage.behaviors[0]
            g['nodes'].append({'task_id':'LOCAL','objective':'Record a local refusal without sending.','requirement_ids':[local.behavior_requirement_id],'depends_on':['INTAKE'],'optional_dependencies':[],'required_resources':[],'operation_kind':'local_logic'})
            node=g['nodes'][-1];issue=next(i for i in a.issues if i.severity=='blocking')
            d={'contract':'issue_scope/1','project_id':'parcel','source_version':1,'analysis_revision':1,'analysis_digest':digest(p['requirements']),'node_digest':digest(node),'original_requirement_id':local.provenance_requirement_ids[0],'behavior_requirement_id':local.behavior_requirement_id,'issue_id':issue.issue_id,'target_task_id':'LOCAL','behavior_text':node['objective'],'evidence':[{'source_id':segments[2].source_id,'quote':segments[2].text}],'verdict':'DOES_NOT_APPLY','justification':'The synthetic source explicitly distinguishes recording local refusal from sending.','reviewer_origin':'independent_semantic_session','review_ref':'m23-semantic-r19-w04'}
            w=register(core,p,{},[d]);ctx=OfflineScopeReview(core.root,'parcel',OfflineScopeWitness(**w));graph=ArchitectureProposal.model_validate(g)
            waiting=validate_architecture(graph,a,offline_scope=ctx);self.assertIn('dependency:INTAKE',waiting['blockers']['LOCAL'])
            ready=validate_architecture(graph,a,completed=['INTAKE'],offline_scope=ctx);self.assertIn('LOCAL',ready['ready'])
            self.assertIn('specification:'+issue.issue_id,ready['blockers']['VENDOR']);self.assertIn('authorization',ready['blockers']['VENDOR'])
            self.assertFalse(ready['execution_authorized'])

if __name__=='__main__':unittest.main()
