"""Bounded deterministic test runner; records command, timing, exit and interruption."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from athis_autopilot.installation import stop_process_tree
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
TARGETS=['evaluations.m2_7.test_acceptance','evaluations.m2_3.test_scope_acceptance','evaluations.m2_3.test_security','evaluations.m2_2.test_lineage','evaluations.m2_2.test_integration','evaluations.m2_2.test_parcel_persistence','tests.test_product_planning','tests.test_planning_graph','tests.test_planning_increments','tests.test_planning_acceptance','tests.test_product_plan_recovery','tests.test_product_plan_approval','tests.test_planning_diagnostics','tests.test_m13_increment_projection','tests.test_planning_input','tests.test_architecture_schema_contract','tests.test_authorization_schema_contract','tests.test_planning_context_budget']
def run(kind,timeout):
    command=[sys.executable,'-B','-m','unittest']+(['discover','-s','tests'] if kind=='full' else TARGETS)
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['PYTHONUTF8']='1'
    env['PYTHONPATH']=str(ROOT/'tests')+os.pathsep+str(ROOT)
    started=time.monotonic()
    proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=os.name!='nt')
    interrupted=False
    try:stdout,stderr=proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        interrupted=True;stop_process_tree(proc);stdout,stderr=proc.communicate()
    seconds=round(time.monotonic()-started,3)
    output=stdout.decode('utf8','replace')+stderr.decode('utf8','replace')
    if interrupted:output+='\nTIMEOUT: full result incomplete; not a PASS.\n'
    (OUT/(kind+'.log')).write_text(output,encoding='utf8')
    result={'kind':kind,'cwd':str(ROOT),'command':command,'timeout_seconds':timeout,'duration_seconds':seconds,'exit_code':proc.returncode,'interrupted':interrupted,'status':'BLOCKED' if interrupted else 'PASS' if proc.returncode==0 else 'FAIL'}
    (OUT/(kind+'_result.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2));print(output[-2500:])
    return 0 if interrupted else proc.returncode
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['targeted','full']);p.add_argument('--timeout',type=int,default=300);a=p.parse_args();raise SystemExit(run(a.kind,a.timeout))
