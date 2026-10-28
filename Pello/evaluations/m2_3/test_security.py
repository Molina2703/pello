"""Additional adversarial checks; fixed preimplementation acceptance is unchanged."""
import copy,json,tempfile,unittest
from pathlib import Path
from athis_autopilot.issue_scope import OfflineScopeReview,OfflineScopeWitness
from athis_autopilot.product_planning import AcceptedAnalysis
from athis_autopilot.planning_contracts import ArchitectureProposal,validate_architecture
from athis_autopilot.pipeline import IncrementalPipeline
from athis_autopilot.pipeline_contracts import PipelinePolicy
from athis_autopilot.engines import CodexBlocked
from evaluations.m2_3.fixture_support import parcel,decision,register,PHASE

class AdditionalSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(prefix='pello_m23_security_');cls.core,cls.p,cls.stages=parcel(Path(cls.tmp.name)/'runtime')
        cls.a=AcceptedAnalysis.model_validate(cls.p['requirements']);cls.g=ArchitectureProposal.model_validate(cls.stages['architecture']['proposal']);cls.d=decision(cls.p,cls.g.model_dump(mode='json'))
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def context(self,decisions=None):
        w=register(self.core,self.p,self.stages,decisions or [self.d]);return OfflineScopeReview(self.core.root,'parcel',OfflineScopeWitness(**w)),w
    def validate(self,ctx,a=None):return validate_architecture(self.g,a or self.a,completed=['W01','W02','W03'],offline_scope=ctx)
    def test_operation_provenance_missing_state_and_STOP(self):
        for column,value in [('role','planner'),('status','IN_FLIGHT'),('request','{}'),('response',None)]:
            ctx,_=self.context()
            with self.core.db() as cx:cx.execute('UPDATE pello_product_operations SET '+column+'=? WHERE project_id=? AND phase=?',(value,'parcel',PHASE))
            with self.subTest(column=column),self.assertRaises(ValueError):self.validate(ctx)
        for field in ('mode','fixture_id','review_ref'):
            ctx,_=self.context()
            with self.core.db() as cx:
                row=cx.execute('SELECT request FROM pello_product_operations WHERE project_id=? AND phase=?',('parcel',PHASE)).fetchone();request=json.loads(row[0]);request[field]='changed'
                cx.execute('UPDATE pello_product_operations SET request=? WHERE project_id=? AND phase=?',(json.dumps(request),'parcel',PHASE))
            with self.subTest(field=field),self.assertRaises(ValueError):self.validate(ctx)
        ctx,_=self.context()
        with self.core.db() as cx:cx.execute('DELETE FROM pello_product_operations WHERE project_id=? AND phase=?',('parcel',PHASE))
        with self.assertRaises(ValueError):self.validate(ctx)
        ctx,_=self.context();marker=self.core.root/'.offline-scope-fixture.json';marker.unlink()
        with self.assertRaises(ValueError):self.validate(ctx)
        ctx,_=self.context();stop=self.core.root/'STOP';stop.write_text('fixture stop')
        try:
            with self.assertRaises(ValueError):self.validate(ctx)
        finally:stop.unlink()
    def test_matching_untrusted_witness_origin_rejected(self):
        for origin in ('planner','coder','unknown','reviewed_true'):
            d=copy.deepcopy(self.d);d['reviewer_origin']=origin
            w=register(self.core,self.p,self.stages,[d]);w['reviewer_origin']=origin
            with self.subTest(origin=origin),self.assertRaises(ValueError):
                OfflineScopeReview(self.core.root,'parcel',OfflineScopeWitness(**w))
    def test_strict_versions_duplicate_evidence_and_decisions(self):
        for field in ('source_version','analysis_revision'):
            for value in (True,1.0,'1'):
                d=copy.deepcopy(self.d);d[field]=value
                with self.subTest(field=field,value=value),self.assertRaises(ValueError):self.validate(self.context([d])[0])
        d=copy.deepcopy(self.d);d['evidence'].append(copy.deepcopy(d['evidence'][0]))
        with self.assertRaises(ValueError):self.validate(self.context([d])[0])
        with self.assertRaises(ValueError):self.validate(self.context([self.d,self.d])[0])
    def test_authoritative_analysis_revision_and_joint_marker_loss(self):
        for mode in ('body','all_markers','revision'):
            ctx,_=self.context()
            with self.core.db() as cx:
                version=cx.execute('SELECT analysis FROM pello_product_versions WHERE project_id=?',('parcel',)).fetchone()[0]
                row=dict(cx.execute('SELECT * FROM pello_product_analysis_history WHERE project_id=? ORDER BY revision DESC LIMIT 1',('parcel',)).fetchone())
                changed=json.loads(version)
                if mode=='body':changed['requirements'][0]['normalized']+=' modified'
                elif mode=='all_markers':
                    changed.pop('behavior_lineage')
                    for r in changed['requirements']:r.pop('behavior_lineage_version',None)
                else:
                    cx.execute('INSERT INTO pello_product_analysis_history VALUES(?,?,?,?,?,?,?,?)',('parcel',1,2,row['analysis_json'],row['review_json'],'ANALYSIS_ACCEPTED','new fixture revision','fixture'))
                if mode!='revision':
                    cx.execute('UPDATE pello_product_versions SET analysis=? WHERE project_id=?',(json.dumps(changed),'parcel'))
                    cx.execute('UPDATE pello_product_analysis_history SET analysis_json=? WHERE project_id=?',(json.dumps(changed),'parcel'))
            try:
                with self.subTest(mode=mode),self.assertRaises(ValueError):self.validate(ctx,AcceptedAnalysis.model_validate(changed))
            finally:
                with self.core.db() as cx:
                    cx.execute('DELETE FROM pello_product_analysis_history WHERE project_id=? AND revision=2',('parcel',))
                    cx.execute('UPDATE pello_product_versions SET analysis=? WHERE project_id=?',(version,'parcel'))
                    cx.execute('UPDATE pello_product_analysis_history SET analysis_json=? WHERE project_id=? AND revision=1',(row['analysis_json'],'parcel'))
    def test_saved_offline_result_stripping_and_resume_rejected(self):
        from evaluations.m2_3.replay import reconstruct
        ctx,w=self.context();result=reconstruct(self.core.root,'parcel',w)
        self.assertEqual(result['manifest_inspection']['scope_mode'],'isolated_offline_scope')
        self.assertFalse(result['manifest_inspection']['production_release_enabled'])
        stripped=copy.deepcopy(result);stripped['plan']['manifest'].pop('execution_mode')
        with self.core.db() as cx:cx.execute('UPDATE pello_product_operations SET response=? WHERE project_id=? AND phase=?',(json.dumps(stripped),'parcel','offline-scope-result'))
        try:
            with self.assertRaises(ValueError):reconstruct(self.core.root,'parcel',w)
        finally:
            with self.core.db() as cx:cx.execute('DELETE FROM pello_product_operations WHERE project_id=? AND phase=?',('parcel','offline-scope-result'))
        with tempfile.TemporaryDirectory() as td:
            pipeline=IncrementalPipeline(Path(td))
            with pipeline.db() as cx:cx.execute('INSERT INTO pello_pipeline_projects VALUES(?,?,?,?,?,?)',('offline',json.dumps(result['plan']['manifest']),PipelinePolicy().model_dump_json(),None,None,'fixture'))
            with self.assertRaises(CodexBlocked):pipeline.run_pipeline('offline')
    def test_production_persist_and_reconstruct_remain_conservative(self):
        self.context()
        directory=self.core.folder('parcel')/'evidence/version-1/planning';directory.mkdir(parents=True,exist_ok=True)
        for name,value in self.stages.items():(directory/(name+'.json')).write_text(json.dumps(value),encoding='utf8')
        plan=self.core.persist_plan('parcel');rebuilt=self.core.reconstruct_plan('parcel')['plan']
        self.assertEqual(plan,rebuilt);self.assertNotIn('execution_mode',rebuilt['manifest'])
        self.assertIn('specification:ISS-f1ee3142ec14',rebuilt['readiness']['blockers']['W04'])
        self.assertFalse(rebuilt['execution_authorized'])

if __name__=='__main__':unittest.main()
