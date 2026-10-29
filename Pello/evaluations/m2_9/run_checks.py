"""Fixed reviewed test lists, bounded subprocess, actual exit/log evidence."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FOCUSED = ['evaluations.m2_9.test_acceptance', 'evaluations.m2_8.test_acceptance',
           'evaluations.m2_7.test_acceptance', 'evaluations.m2_3.test_scope_acceptance',
           'evaluations.m2_3.test_security', 'evaluations.m2_2.test_lineage',
           'evaluations.m2_2.test_integration', 'evaluations.m2_2.test_parcel_persistence',
           'tests.test_pipeline', 'tests.test_verification_source', 'tests.test_pipeline_worker', 'tests.test_phase2_bridge', 'tests.test_product_plan_recovery',
           'tests.test_product_plan_approval', 'tests.test_planning_diagnostics']


def main():
    mode = sys.argv[1]
    targets = {'acceptance': ['evaluations.m2_9.test_acceptance'], 'focused': FOCUSED,
               'full': ['discover', '-s', 'tests']}[mode]
    command = [sys.executable, '-B', '-m', 'unittest', *targets]
    env = os.environ.copy()
    env.update(PYTHONPATH=str(ROOT / 'tests') + os.pathsep + str(ROOT), PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    started = time.monotonic()
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, shell=False, capture_output=True,
                                text=True, encoding='utf8', timeout=480)
        output = result.stdout + result.stderr
        code = result.returncode
    except subprocess.TimeoutExpired as exc:
        output = 'TIMEOUT; incomplete, not PASS\n' + str(exc.stdout or '') + str(exc.stderr or '')
        code = 124
    record = {'mode': mode, 'command': command, 'cwd': str(ROOT), 'duration_seconds': round(time.monotonic() - started, 3),
              'exit_code': code, 'timeout': code == 124, 'status': 'BLOCKED' if code == 124 else 'PASS' if code == 0 else 'FAIL'}
    (HERE / (mode + '.log')).write_text(output, encoding='utf8')
    (HERE / (mode + '_result.json')).write_text(json.dumps(record, indent=2), encoding='utf8')
    print(json.dumps(record)); print(output[-1800:])
    raise SystemExit(code)


if __name__ == '__main__':
    main()
