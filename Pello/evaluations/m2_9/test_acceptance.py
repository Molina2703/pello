"""Independent protected M2.9 definitions; execute only after fresh security GO.

These tests invoke actual unchanged Core. They never supply a Reviewer PASS,
patch verification results, reset stages, or modify historical artifacts.
The final case requires the separately reviewed genuine demonstration first.
"""
from contextlib import ExitStack, closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M28 = ROOT / 'evaluations/m2_8'
PINS = {
    'parcelproof_local.py': '1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb',
    'test_acceptance.py': '9b171f9680bc9cf10f576d372bca3a0043e7a1beb6ea9e63f1fa4b1cfe4698be',
    'restart_probe.py': '3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77',
    'PROTECTED_TEST_PLAN.md': 'b66efab102f1901f0ac77dd64fa701864160d12b35f096eceb5a971e384b26c2',
    'protected_hashes.json': 'd07bddb9250bae00c6abd8a4551ebd0b7766f549af63ca6c7c27f852aaa6aba9',
}
CORE_PINS = {
    'pipeline.py': '04cfafcd0561946c5fe08f6935d92f31480a575a927e2c213f7a47c6cb1521b1',
    'pipeline_store.py': '6be6ba1ffaabd4cab25102ca7d7a785f5e87d0c67384bd088b2403c82f15b03f',
    'supervised.py': '207529b704cdfd1b50cf64123727f943ea105c03b2e8e859673afe36abbcd6d5',
    'verification_worker.py': '2baeabdce428f1e158b597ac154dc34ceb58215a5f4113a88f56705519cdae1a',
    'bridge.py': '77b57896e64d560d1b2496aa81a34098f6eb84623c95c41addc7eb96913fffb0',
    'supervisor.py': 'bb4f1082fa06b20731ff721f4a5d98ee6b30704ed1cd8d17e3a57d6fed44f7fb',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def deny(*args, **kwargs):
    raise AssertionError('M2.9 attempted network or arbitrary shell execution')


@contextmanager
def no_network_or_shell():
    # Trusted Core uses fixed argument-vector Git/Python processes; those remain
    # available. The unchanged M2.8 suite guards all business imports/API calls.
    with ExitStack() as guard:
        for owner, name in ((socket, 'socket'), (socket, 'create_connection'),
                            (os, 'system'), (os, 'popen')):
            guard.enter_context(patch.object(owner, name, deny))
        yield


class ControlledCoreAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from evaluations.m2_9 import integration
        cls.integration = integration

    def setUp(self):
        self.assert_preserved()
        self.tmp = tempfile.TemporaryDirectory(prefix='pello_m29_')
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)

    def tearDown(self):
        self.assert_preserved()

    def assert_preserved(self):
        self.assertEqual({name: sha(M28 / name) for name in PINS}, PINS)
        self.assertEqual({name: sha(ROOT / 'athis_autopilot' / name) for name in CORE_PINS}, CORE_PINS)
        manifest = json.loads((HERE / 'protected_hashes.json').read_text(encoding='utf-8'))
        for name, expected in manifest['sha256'].items():
            self.assertEqual(sha(HERE / name), expected, name)

    def prepared(self, *, failing=False):
        from athis_autopilot.pipeline import IncrementalPipeline
        with no_network_or_shell():
            core, pid, backend = self.integration.setup(self.directory, failing=failing)
        self.assertIs(type(core), IncrementalPipeline)
        self.assertEqual(type(core).run_pipeline.__module__, 'athis_autopilot.pipeline')
        self.assertEqual(type(core)._run_suite.__module__, 'athis_autopilot.pipeline')
        self.assertEqual(core.root.resolve().parent, self.directory.resolve())
        return core, pid, backend

    def reviewed_pending(self):
        core, pid, backend = self.prepared()
        with no_network_or_shell():
            report = self.integration.run_to_review(core, pid)
        self.assertFalse(report['passed'])
        self.assertTrue(report['integrity'], report['blocker'])
        self.assertEqual(report['evidence_class'], 'TESTED WITH MOCKS')
        self.assertEqual([a['stage'] for a in report['attempts']], ['VERIFIED'])
        self.assertEqual(report['checkpoints'], [])
        self.assertEqual(backend.calls, ['planner', 'executor', 'reviewer'])
        return core, pid, backend, report

    def test_T01_T02_exact_artifact_and_protected_identity(self):
        self.assertEqual(self.integration.pins(), PINS)
        self.assertEqual(self.integration.check_inputs(), PINS)
        core, pid, backend = self.prepared()
        self.assertEqual(backend.calls, [])
        self.assertEqual(core.project(pid)['stage'], 'NEW')
        acceptance = core.folder(pid) / 'acceptance'
        wrappers = list(acceptance.rglob('test_m28_delivery.py'))
        self.assertEqual(len(wrappers), 1)
        self.assertEqual(sha(wrappers[0]), sha(HERE / 'test_m28_delivery.py'))
        nested = wrappers[0].parent / 'evaluations/m2_8'
        self.assertEqual({name: sha(nested / name) for name in PINS}, PINS)
        self.assertFalse(list(acceptance.rglob('__init__.py')))
        self.assertEqual(core.manifest(pid).increments[0].expected_tests, 16)

    def test_T03_T04_T05_actual_core_worker_executes_all_sixteen(self):
        core, pid, backend, report = self.reviewed_pending()
        self.integration.check_prepared(core, pid)
        attempt = report['attempts'][0]
        before, after = (json.loads(attempt[key]) for key in ('before_snapshot', 'after_snapshot'))
        changed = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
        self.assertEqual(changed, {'evaluations/m2_8/parcelproof_local.py', 'ARTIFACT.json'})
        self.assertEqual(after['evaluations/m2_8/parcelproof_local.py'], PINS['parcelproof_local.py'])
        verification = next(e for e in report['exchanges'] if e['kind'] == 'verification')
        self.assertEqual(verification['origin'], 'independent_python')
        self.assertTrue(verification['payload']['passed'])
        suite = verification['payload']['suites'][0]
        self.assertEqual(suite['counts'], {'tests_executed': 16, 'passed': 16, 'failed': 0,
                         'skipped': 0, 'materialized_integrity': True, 'successful': True})
        self.assertTrue(suite['source_integrity'])
        self.assertFalse(suite['timed_out'])
        self.assertIn('verification_worker.py', suite['reproduction'])
        evidence = core.folder(pid) / suite['evidence_directory']
        self.assertEqual(json.loads((evidence / 'tests.json').read_text()), suite['counts'])
        log = (evidence / 'tests.log').read_text(encoding='utf-8')
        for number in range(1, 17):
            self.assertIn('test_T%02d_' % number, log)
        self.assertIn('Ran 16 tests', log)
        self.assertFalse(report['full_v1_complete'])
        self.assertEqual(report['external_integration'], 'NOT IMPLEMENTED')

    def test_T06_genuine_mandatory_failure_blocks_with_original_sixteen(self):
        core, pid, backend = self.prepared(failing=True)
        with no_network_or_shell():
            report = core.run_pipeline(pid)
        self.assertFalse(report['passed'])
        self.assertEqual(report['stage'], 'BLOCKED')
        self.assertEqual([a['stage'] for a in report['attempts']], ['FAILED'])
        self.assertEqual(report['checkpoints'], [])
        self.assertEqual(backend.calls, ['planner', 'executor'])
        verification = next(e['payload'] for e in report['exchanges'] if e['kind'] == 'verification')
        counts = verification['suites'][0]['counts']
        self.assertFalse(verification['passed'])
        self.assertEqual((counts['tests_executed'], counts['passed'], counts['failed'], counts['skipped']), (17, 16, 1, 0))
        self.assertFalse(counts['successful'])
        self.assertTrue(counts['materialized_integrity'])
        self.assertIn('M2.9 deterministic protected failure propagation probe', report['attempts'][0]['feedback'])
        self.assertEqual(core.policy(pid).max_attempts, 1)

    def test_T07_test_corruption_blocks_before_backend(self):
        core, pid, backend = self.prepared()
        target = next((core.folder(pid) / 'acceptance').rglob('test_m28_delivery.py'))
        target.chmod(0o644)
        target.write_bytes(target.read_bytes() + b'\n# controlled disposable corruption\n')
        with no_network_or_shell():
            report = core.run_pipeline(pid)
        self.assertFalse(report['passed'])
        self.assertEqual(report['stage'], 'BLOCKED')
        self.assertIn('Protected acceptance suite changed', report['blocker'])
        self.assertEqual(backend.calls, [])
        self.assertEqual(report['checkpoints'], [])

    def test_T08_implementation_drift_rejects_review_allowance(self):
        core, pid, backend, report = self.reviewed_pending()
        path = core.folder(pid) / 'workspace/evaluations/m2_8/parcelproof_local.py'
        path.chmod(0o644)
        path.write_bytes(path.read_bytes() + b'\n# disposable source drift\n')
        with self.assertRaises((ValueError, RuntimeError)):
            self.integration.check_prepared(core, pid)
        with no_network_or_shell():
            report = core.run_pipeline(pid)
        self.assertFalse(report['passed'])
        self.assertEqual(report['stage'], 'BLOCKED')
        self.assertIn('Source drift', report['blocker'])
        self.assertEqual(backend.calls, ['planner', 'executor', 'reviewer'])
        self.assertEqual(report['checkpoints'], [])

    def test_T09_T10_durable_sql_and_fresh_process_are_identical(self):
        core, pid, backend, report = self.reviewed_pending()
        with closing(sqlite3.connect('file:' + core.db_path.as_posix() + '?mode=ro', uri=True)) as cx:
            self.assertEqual(cx.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
            self.assertEqual(cx.execute('SELECT count(*) FROM pello_pipeline_exchanges WHERE project_id=? AND kind=?',
                                        (pid, 'verification')).fetchone()[0], 1)
        before = sha(core.db_path)
        recorded = self.integration.reconstruct(core.root, pid)
        self.assertEqual(set(recorded), {'project', 'config', 'tasks', 'attempts', 'exchanges', 'operations', 'checkpoints', 'sessions'})
        self.assertEqual(recorded['project'], core.project(pid))
        self.assertEqual(recorded['attempts'], report['attempts'])
        self.assertEqual(recorded['exchanges'], report['exchanges'])
        code = ('import json,sys; from evaluations.m2_9.integration import reconstruct; '
                'print(json.dumps(reconstruct(sys.argv[1],sys.argv[2]),sort_keys=True))')
        result = subprocess.run([sys.executable, '-B', '-c', code, str(core.root), pid],
                                cwd=ROOT, shell=False, check=True, capture_output=True,
                                text=True, encoding='utf-8', timeout=20)
        self.assertEqual(result.stderr, '')
        self.assertEqual(json.loads(result.stdout), recorded)
        self.assertEqual(sha(core.db_path), before, 'Reconstruction must not mutate SQLite')

    def test_T11_T14_missing_independent_review_never_retries_or_completes(self):
        core, pid, backend, report = self.reviewed_pending()
        operation = next(o for o in report['operations'] if o['phase'].endswith('/review'))
        self.assertEqual(operation['status'], 'IN_FLIGHT')
        self.assertIsNone(operation['response'])
        self.assertFalse(any(e['kind'] == 'review' for e in report['exchanges']))
        request = json.loads(operation['request'])
        self.assertEqual(request['role'], 'reviewer')
        context = json.loads(request['prompt'].split('PIPELINE CONTEXT (JSON):\n', 1)[1])
        self.assertEqual(set(context['actual_source']), {'ARTIFACT.json', 'evaluations/m2_8/parcelproof_local.py'})
        self.assertEqual(context['verification']['suites'][0]['counts']['passed'], 16)
        self.assertNotIn('global_plan', context)
        self.assertNotIn('reasoning_summary', context)
        self.assertNotIn('execution_summary', context)
        with no_network_or_shell():
            resumed = core.run_pipeline(pid)
        self.assertFalse(resumed['passed'])
        self.assertEqual(resumed['stage'], 'BLOCKED')
        self.assertIn('Unresolved in-flight', resumed['blocker'])
        self.assertEqual(resumed['checkpoints'], [])
        self.assertEqual(resumed['attempts'][0]['stage'], 'VERIFIED')
        self.assertEqual(backend.calls, ['planner', 'executor', 'reviewer'])

    def test_T12_T13_permissions_and_original_offline_guard(self):
        from athis_autopilot.engines import CodexBlocked
        core, pid, backend = self.prepared()
        manifest = core.manifest(pid).model_dump()
        self.assertIsNone(manifest.get('execution_mode'))
        for tool in manifest['tools']:
            if tool['enabled']:
                self.assertIn(tool['tool'], ('python', 'git'))
                self.assertEqual(tool['environment'], 'local')
                self.assertFalse(tool['connection_ref'])
                self.assertFalse(tool['resource_ids'])
        manifest['execution_mode'] = 'isolated_offline_scope'
        target = self.directory / 'negative-offline-manifest.json'
        target.write_text(json.dumps(manifest), encoding='utf-8')
        with self.assertRaises(CodexBlocked):
            core.create_pipeline(core.folder(pid) / 'SPEC.md', core.folder(pid) / 'acceptance',
                                 target, project_id='m29-forbidden-offline')
        self.assertEqual(backend.calls, [])
        self.assertFalse((core.root / 'supervised/m29-forbidden-offline').exists())

    def test_T16_T17_storage_boundary_and_preservation(self):
        with tempfile.TemporaryDirectory(prefix='unrelated_m29_') as unrelated:
            with self.assertRaises(ValueError):
                self.integration.setup(Path(unrelated))
        nested = self.directory / 'pello_m29_nested'
        nested.mkdir()
        with self.assertRaises(ValueError):
            self.integration.setup(nested)
        with self.assertRaises(ValueError):
            self.integration.setup(self.directory / 'missing')
        self.assert_preserved()

    def test_T15_T18_genuine_separate_review_checkpoint_and_claim_limits(self):
        # No test authors or returns PASS: these files exist only after the
        # separately scoped Reviewer has inspected real verifier evidence.
        demo = json.loads((HERE / 'demonstration.json').read_text(encoding='utf-8'))
        root, pid = Path(demo['root']), demo['project_id']
        recorded = self.integration.reconstruct(root, pid)
        self.assertEqual(recorded, json.loads((HERE / 'recorded_core.json').read_text(encoding='utf-8')))
        self.assertEqual(recorded['project']['stage'], 'COMPLETE')
        self.assertEqual(recorded['project']['evidence_class'], 'TESTED WITH MOCKS')
        self.assertEqual([a['stage'] for a in recorded['attempts']], ['APPROVED'])
        self.assertEqual([t['state'] for t in recorded['tasks']], ['APPROVED'])
        checkpoint, = recorded['checkpoints']
        self.assertEqual(checkpoint['stage'], 'COMMITTED')
        self.assertEqual(json.loads(checkpoint['snapshot']), json.loads(recorded['attempts'][0]['after_snapshot']))
        review, = [e for e in recorded['exchanges'] if e['kind'] == 'review']
        self.assertEqual(review['origin'], 'independent_reviewer_ai_read_only')
        self.assertEqual(review['payload']['verdict'], 'PASS')
        verification, = [e for e in recorded['exchanges'] if e['kind'] == 'verification']
        self.assertTrue(verification['payload']['passed'])
        self.assertEqual(verification['payload']['suites'][0]['counts']['passed'], 16)
        workspace = root / 'supervised' / pid / 'workspace'
        result = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=workspace, shell=False,
                                check=True, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.stdout.strip(), checkpoint['commit_sha'])
        component = subprocess.run(['git', 'show', 'HEAD:evaluations/m2_8/parcelproof_local.py'],
                                   cwd=workspace, shell=False, check=True, capture_output=True, timeout=10)
        self.assertEqual(hashlib.sha256(component.stdout).hexdigest(), PINS['parcelproof_local.py'])
        receipt = json.loads((workspace / 'ARTIFACT.json').read_text(encoding='utf-8'))
        self.assertTrue(receipt['pre_existing'])
        self.assertFalse(receipt['execution_authorized'])
        self.assertEqual(receipt['evidence_class'], 'TESTED WITH MOCKS')
        self.assertTrue(receipt['limitations'])
        self.assertEqual(receipt['protected_sha256'], PINS)


if __name__ == '__main__':
    unittest.main()
