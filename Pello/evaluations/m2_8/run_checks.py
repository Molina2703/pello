"""Fixed bounded test invocations; never dispatches candidate business code generically."""
import json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
TARGETS=['evaluations.m2_8.test_acceptance','evaluations.m2_7.test_acceptance','evaluations.m2_3.test_scope_acceptance','evaluations.m2_3.test_security','evaluations.m2_2.test_lineage','evaluations.m2_2.test_integration','evaluations.m2_2.test_parcel_persistence','tests.test_planning_graph','tests.test_planning_increments','tests.test_planning_acceptance','tests.test_planning_diagnostics','tests.test_product_plan_recovery','tests.test_product_plan_approval']
def main():
    kind=sys.argv[1]
    args={'acceptance':['evaluations.m2_8.test_acceptance'],'focused':TARGETS,'full':['discover','-s','tests']}[kind]
    command=[sys.executable,'-B','-m','unittest',*args]
    env=os.environ.copy();env.update(PYTHONPATH=str(ROOT/'tests')+os.pathsep+str(ROOT),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    started=time.monotonic()
    try:
        proc=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf8',timeout=420 if kind=='full' else 240)
        output=proc.stdout+proc.stderr;code=proc.returncode;status='PASS' if code==0 else 'FAIL'
    except subprocess.TimeoutExpired as exc:
        output='TIMEOUT: incomplete run, not PASS\n'+str(exc.stdout or '')+str(exc.stderr or '');code=124;status='BLOCKED'
    result={'kind':kind,'command':command,'cwd':str(ROOT),'exit_code':code,'duration_seconds':round(time.monotonic()-started,3),'status':status,'timeout':code==124}
    (HERE/(kind+'.log')).write_text(output,encoding='utf8')
    (HERE/(kind+'_result.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result));print(output[-1800:])
    raise SystemExit(code)
if __name__=='__main__':main()
