"""Produce compact before/after and fresh-process evidence using real local components."""
import json,subprocess,sys,tempfile
from pathlib import Path
from athis_autopilot.issue_scope import OfflineScopeReview,OfflineScopeWitness
from athis_autopilot.product_planning import AcceptedAnalysis
from athis_autopilot.planning_contracts import ArchitectureProposal,validate_architecture
from evaluations.m2_3.fixture_support import ROOT,PHASE,digest,parcel,decision,register
from evaluations.m2_3.replay import reconstruct

OUT=Path(__file__).resolve().parent

def run():
    with tempfile.TemporaryDirectory(prefix='pello_m23_trace_') as td:
        core,payload,stages=parcel(Path(td)/'runtime')
        with core.db() as cx:tables_before=[r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        d=decision(payload,stages['architecture']['proposal']);w=register(core,payload,stages,[d]);ctx=OfflineScopeReview(core.root,'parcel',OfflineScopeWitness(**w))
        result=reconstruct(core.root,'parcel',w)
        witness=Path(td)/'harness-witness.json';witness.write_text(json.dumps(w),encoding='utf8')
        proc=subprocess.run([sys.executable,'-B','-m','evaluations.m2_3.replay',str(core.root),'parcel',str(witness)],cwd=ROOT,capture_output=True,text=True,encoding='utf8',check=True)
        reloaded=json.loads(proc.stdout)
        if reloaded!=result:raise AssertionError('Fresh-process reconstruction differs')
        with core.db() as cx:
            tables_after=[r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            version=json.loads(cx.execute('SELECT analysis FROM pello_product_versions WHERE project_id=?',('parcel',)).fetchone()[0])
            history=json.loads(cx.execute('SELECT analysis_json FROM pello_product_analysis_history WHERE project_id=?',('parcel',)).fetchone()[0])
            request=json.loads(cx.execute('SELECT request FROM pello_product_operations WHERE project_id=? AND phase=?',('parcel',PHASE)).fetchone()[0]);request['review_ref']='injected'
            cx.execute('UPDATE pello_product_operations SET request=? WHERE project_id=? AND phase=?',(json.dumps(request),'parcel',PHASE))
        a=AcceptedAnalysis.model_validate(payload['requirements']);g=ArchitectureProposal.model_validate(stages['architecture']['proposal'])
        try:validate_architecture(g,a,completed=['W01','W02','W03'],offline_scope=ctx)
        except ValueError as exc:rejection=str(exc)
        else:raise AssertionError('Manipulated review unexpectedly released work')
        fallback=validate_architecture(g,a,completed=['W01','W02','W03'])
        trace={'mode':'isolated_offline_scope','production_release_enabled':False,'execution_authorized':False,
          'scenario_1_no_decision':result['baseline'],
          'scenario_2_valid_decision_incomplete_dependencies':result['waiting'],
          'scenario_3_valid_decision_completed_prerequisites':result['effective'],
          'scenario_4_protected_W06':result['effective']['blockers']['W06'],
          'scenario_5_W05_W07_W08':{k:result['effective']['blockers'][k] for k in ('W05','W07','W08')},
          'scenario_6_manipulated_review':{'rejected':True,'reason':rejection,'baseline_restored':fallback},
          'manifest_inspection':result['manifest_inspection'],'criteria_count':result['criteria_count']}
        persistence={'normalizer':'ProductPlanningCore.understand -> normalize_analysis','planner_fixture':'ParcelBackend from M2.2; no live Planner',
          'analysis_review':'FakeBackend fixture PASS; independent semantic review is a separate activity, not a production SDK ingestion',
          'store':'existing SQLite versions/analysis_history/operations in TemporaryDirectory',
          'analysis_identity':digest(payload['requirements']),'analysis_version_history_unchanged':version==history==payload['requirements'],
          'reconstruction_before_digest':digest(result),'reconstruction_after_digest':digest(reloaded),'fresh_process_exit':proc.returncode,
          'schema_tables_unchanged':tables_before==tables_after,'new_tables':sorted(set(tables_after)-set(tables_before)),
          'bound_review_digest':w['review_digest'],'node_digest':d['node_digest'],'decision':d,'production_release_enabled':False}
        (OUT/'functional_trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        (OUT/'persistence_evidence.json').write_text(json.dumps(persistence,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(json.dumps({'w04_before':result['baseline']['blockers']['W04'],'w04_after':result['effective']['blockers']['W04'],'ready':result['effective']['ready'],'fresh_process_equal':reloaded==result,'new_tables':persistence['new_tables'],'tampering_rejected':True},indent=2))

if __name__=='__main__':run()
