"""Invoke the existing Core, hand off to a real Reviewer, then resume normally."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from athis_autopilot.pipeline import IncrementalPipeline
from evaluations.m2_9.integration import FixedBackend, setup, run_to_review, reconstruct, check_prepared, PID

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def write(name, data):
    (HERE / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def main():
    mode = sys.argv[1]
    started = time.monotonic()
    if mode == 'prepare':
        if (HERE / 'demonstration.json').exists():
            raise ValueError('Existing demo must be reviewed/resumed, not silently replaced')
        container = Path(tempfile.mkdtemp(prefix='pello_m29_'))
        core, pid, backend = setup(container)
        result = run_to_review(core, pid)
        if not result['attempts'] or result['attempts'][0]['stage'] != 'VERIFIED' or result['passed'] or result['checkpoints']:
            raise ValueError('Real Core verifier did not reach the expected review handoff: ' + result['blocker'])
        folder = core.folder(pid)
        request = folder / 'evidence/LOCAL-CHECK/attempt-1/review/review_request.json'
        write('demonstration.json', {'root': str(core.root), 'project_id': pid, 'review_request': str(request),
              'scope': 'existing reviewed artifact; local deterministic adapter; no generation/external authority',
              'prepare_seconds': round(time.monotonic() - started, 3)})
        write('pre_review_core.json', reconstruct(core.root, pid))
        print(json.dumps({'stage': result['stage'], 'attempt': result['attempts'][0]['stage'], 'request': str(request), 'passed': False}))
    elif mode == 'resume':
        info = json.loads((HERE / 'demonstration.json').read_text(encoding='utf8'))
        root, pid = Path(info['root']), info['project_id']
        # Read-only reconstruction validates fixed temp identity before Core init.
        reconstruct(root, pid)
        backend = FixedBackend()
        core = IncrementalPipeline(root, backend=backend)
        backend.core = core
        check_prepared(core, pid)
        result = core.run_pipeline(pid)
        check_prepared(core, pid)
        record = reconstruct(root, pid)
        write('recorded_core.json', record)
        write('core_report.json', result)
        if not result['passed']:
            raise ValueError('Core did not complete: ' + result['blocker'])
        code = ('import json,sys; from evaluations.m2_9.integration import reconstruct; '
                'print(json.dumps(reconstruct(sys.argv[1],sys.argv[2]),sort_keys=True))')
        fresh = subprocess.run([sys.executable, '-B', '-c', code, str(root), pid], cwd=ROOT,
                               shell=False, capture_output=True, text=True, encoding='utf8', check=True, timeout=30)
        if json.loads(fresh.stdout) != record:
            raise ValueError('Fresh-process Core reconstruction differs')
        workspace = core.folder(pid) / 'workspace'
        subprocess.run(['git', 'bundle', 'create', str(HERE / 'delivery.bundle'), '--all'], cwd=workspace,
                       shell=False, check=True, capture_output=True, timeout=30)
        verifier = core.folder(pid) / 'evidence/LOCAL-CHECK/attempt-1/verification/LOCAL-CHECK'
        for name in ('tests.json', 'tests.log'):
            (HERE / ('core_' + name)).write_bytes((verifier / name).read_bytes())
        verification = next(e['payload'] for e in record['exchanges'] if e['kind'] == 'verification')
        write('delivery_trace.json', {'actual_core_entrypoints': ['create_pipeline', 'run_pipeline', 'run_pipeline resume'],
              'inferred_control_flow_states': ['NEW', 'RUNNING', 'PENDING', 'EXECUTED', 'VERIFYING', 'VERIFIED', 'REVIEWED', 'APPROVED', 'COMPLETE'],
              'state_evidence': 'Flow inferred from unchanged Core plus actual pre/post native records; Core does not store a chronological event for every intermediate stage',
              'verification': verification, 'checkpoint': record['checkpoints'][0],
              'fresh_process_equal': True, 'fresh_process_exit_code': fresh.returncode,
              'state_digest': hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest(),
              'worker_exit_code': {'value': 0, 'basis': 'Inferred from unchanged Core _run_suite passed predicate; raw exit integer is not stored by Core'},
              'resume_seconds': round(time.monotonic() - started, 3),
              'autonomous_generation': False, 'autonomous_correction': False,
              'production_execution_authorized': False, 'evidence_class': result['evidence_class']})
        print(json.dumps({'stage': result['stage'], 'passed': result['passed'], 'checkpoint': record['checkpoints'][0]['commit_sha'], 'fresh_process_equal': True}))
    else:
        raise ValueError('Only prepare/resume supported')


if __name__ == '__main__':
    main()
