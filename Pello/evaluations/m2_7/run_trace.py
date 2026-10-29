"""Reproduce controlled before/after trace and real SQLite fresh-process reload."""
import json,tempfile,subprocess,sys,copy
from pathlib import Path
from evaluations.m2_7.fixture import setup,scoped,reconstruct
from evaluations.m2_3.fixture_support import parcel,digest,ROOT,PHASE
from athis_autopilot.product_planning import AcceptedAnalysis
from athis_autopilot.planning_contracts import ArchitectureProposal,validate_architecture
OUT=Path(__file__).resolve().parent

def graph(payload,stages,done,scope=None):
    return validate_architecture(ArchitectureProposal.model_validate(stages['architecture']['proposal']),AcceptedAnalysis.model_validate(payload['requirements']),completed=done,offline_scope=scope)

def run():
    with tempfile.TemporaryDirectory(prefix='m27_evidence_') as td:
        _,old,oldst=parcel(Path(td)/'old')
        core,p,s,m=setup(Path(td)/'revised')
        with core.db() as cx: tables=[r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        scope,w=scoped(core,p,s,m)
        done=['W01','W02','W03','W04']; before=reconstruct(core.root,w)
        code='import json,sys; from pathlib import Path; from evaluations.m2_7.fixture import reconstruct; print(json.dumps(reconstruct(Path(sys.argv[1]),json.loads(sys.argv[2]))))'
        proc=subprocess.run([sys.executable,'-B','-c',code,str(core.root),json.dumps(w)],cwd=ROOT,capture_output=True,text=True,encoding='utf8',check=True,timeout=60)
        after=json.loads(proc.stdout);assert before==after
        states={
          'original_no_decision':graph(old,oldst,done[:-1]),'original_w04_synthetic_complete':graph(old,oldst,done),
          'revised_no_review':graph(p,s,done),'revised_valid_w04_incomplete':graph(p,s,done[:-1],scope),
          'revised_valid_w04_synthetic_complete':graph(p,s,done,scope)}
        with core.db() as cx:
            response=json.loads(cx.execute('SELECT response FROM pello_product_operations WHERE phase=?',(PHASE,)).fetchone()[0])
            version=json.loads(cx.execute('SELECT analysis FROM pello_product_versions').fetchone()[0]);history=json.loads(cx.execute('SELECT analysis_json FROM pello_product_analysis_history').fetchone()[0])
            tables_after=[r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            cx.execute("UPDATE pello_product_operations SET role='planner' WHERE phase=?",(PHASE,))
        try:graph(p,s,done,scope)
        except ValueError as e:invalid={'rejected':True,'reason':str(e),'conservative_fallback':graph(p,s,done)}
        else:raise AssertionError('Planner self-certification accepted')
        result={'mode':'isolated_offline_scope','analysis_revision':1,'analysis_digest':digest(p['requirements']),
            'source_hash':p['requirements']['source_hash'],'meta':m,
            'nodes':s['architecture']['proposal']['nodes'],'issues':p['requirements']['issues'],
            'lineage':p['requirements']['behavior_lineage'],'decisions':response['decisions'],'witness':w,
            'scenarios':states,'invalid_review':invalid,
            'manifest':{'execution_mode':before['plan']['manifest']['execution_mode'],'execution_authorized':before['plan']['execution_authorized'],'w05':next(x for x in before['plan']['manifest']['increments'] if x['task_id']=='W05')},
            'synthetic_completion_inputs':{'waiting':done[:-1],'complete':done},
            'persistence':{'version_history_payload_equal':version==history==p['requirements'],'schema_tables_unchanged':tables==tables_after,'fresh_process_equal':before==after,'before_digest':digest(before),'after_digest':digest(after),'exit_code':proc.returncode},
            'production_reconstruction':before['production']}
        (OUT/'trace.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        print(json.dumps({'w05_before':states['revised_no_review']['blockers']['W05'],'waiting':states['revised_valid_w04_incomplete']['blockers']['W05'],'after':states['revised_valid_w04_synthetic_complete']['blockers']['W05'],'persistence':result['persistence']}))
if __name__=='__main__':run()
