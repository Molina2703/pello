"""Independent protected M2.8 tests. Frozen before implementation.

Execution requires a separate security review. All writes target disposable
direct children of tempfile.gettempdir(); no trusted Pello runtime is imported.
The only subprocess is the fixed reviewed restart_probe.py Python reader.
"""
import ast
import hashlib
import importlib
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STAMP = '2026-10-29T09:00:00+00:00'
LATER = '2026-10-29T09:01:00+00:00'


def deny(*args, **kwargs):
    raise AssertionError('M2.8 component attempted a forbidden external effect')


@contextmanager
def no_external_effects():
    with ExitStack() as stack:
        for owner, name in ((socket, 'socket'), (socket, 'create_connection'),
                            (subprocess, 'Popen'), (subprocess, 'run'),
                            (os, 'system'), (os, 'popen')):
            stack.enter_context(patch.object(owner, name, deny))
        yield


class ParcelProofLocalAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pello_m28_')
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.db = self.directory / 'parcelproof.sqlite3'
        with no_external_effects():
            self.module = importlib.import_module('evaluations.m2_8.parcelproof_local')
            self.store = self.module.LocalHistory(self.directory)

    def call(self, method, *args, **kwargs):
        with no_external_effects():
            return getattr(self.store, method)(*args, **kwargs)

    def operation(self, oid='op-1', package='package:v1', auth='authorization:1'):
        return self.call('record_operation', oid, package, auth, STAMP)

    def timeout(self, oid='op-1', eid='timeout-1'):
        return self.call('record_timeout', oid, eid, LATER, 'evidence:timeout')

    def read(self, oid='op-1'):
        return self.call('get_operation', oid)

    def repeat(self, oid='op-1'):
        return self.call('evaluate_repeat', oid)

    def assert_no_authority(self, result):
        self.assertIs(result['execution_authorized'], False)
        self.assertIs(result['retry_permitted'], False)

    def assert_unknown_refusal(self, result, oid='op-1', refs=None):
        self.assertEqual(result, {
            'refusal_required': True, 'reason': 'UNRESOLVED_UNKNOWN',
            'prior_operation_id': oid, 'execution_authorized': False,
            'retry_permitted': False, 'resolution_references': refs or []})

    def reopen(self):
        with no_external_effects():
            self.store = self.module.LocalHistory(self.directory)

    def probe(self):
        # No shell, command construction, network, or arbitrary business script.
        result = subprocess.run(
            [sys.executable, '-B', str(HERE / 'restart_probe.py'),
             str(self.directory), 'op-1'], cwd=str(ROOT), shell=False,
            check=True, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.stderr, '')
        return json.loads(result.stdout)

    def test_T01_record_new_operation_with_exact_associations(self):
        self.assertIs(self.operation(), True)
        self.assertEqual(self.read(), {
            'operation_id': 'op-1', 'package_ref': 'package:v1',
            'authorization_ref': 'authorization:1', 'occurred_at': STAMP,
            'current_outcome': None, 'history': []})
        self.assertTrue(self.db.is_file())

    def test_T02_timeout_is_unknown_with_linked_evidence(self):
        self.operation()
        self.assertIs(self.timeout(), True)
        saved = self.read()
        self.assertEqual(saved['current_outcome'], 'UNKNOWN')
        self.assertEqual(saved['package_ref'], 'package:v1')
        self.assertEqual(saved['authorization_ref'], 'authorization:1')
        self.assertEqual(saved['history'], [{
            'event_id': 'timeout-1', 'status': 'UNKNOWN', 'occurred_at': LATER,
            'evidence_ref': 'evidence:timeout', 'registration_evidence_ref': None,
            'reason': 'TIMEOUT'}])

    def test_T03_reopen_preserves_unknown_and_exact_history(self):
        self.operation()
        self.timeout()
        before = self.read()
        self.reopen()
        self.assertEqual(self.read(), before)

    def test_T04_fresh_python_process_reads_persisted_history(self):
        self.operation()
        self.timeout()
        observed = self.probe()
        self.assertEqual(observed['operation'], self.read())
        self.assertEqual(observed['repeat'], self.repeat())

    def test_T05_missing_resolution_refuses_and_missing_operation_fails_closed(self):
        self.operation()
        self.timeout()
        self.assert_unknown_refusal(self.repeat())
        with self.assertRaises(ValueError):
            self.repeat('nonexistent-operation')

    def test_T06_evaluation_never_retries_or_mutates_history(self):
        self.operation()
        self.timeout()
        before = self.read()
        for _ in range(3):
            self.assert_unknown_refusal(self.repeat())
        self.assertEqual(self.read(), before)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            tables = [r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
            for table in tables:
                quoted = '"' + table.replace('"', '""') + '"'
                self.assertLessEqual(conn.execute('SELECT count(*) FROM ' + quoted).fetchone()[0], 1)

    def test_T07_references_are_opaque_preserved_synthetic_identifiers(self):
        self.operation(package='package:synthetic-v7', auth='principal:synthetic-ref')
        self.call('record_outcome', 'op-1', 'observed-1', 'RECEIVED', LATER,
                  'agency: synthetic receipt / opaque document')
        self.call('record_resolution_reference', 'op-1', 'note-1', LATER,
                  'document:synthetic-unvalidated')
        saved = self.read()
        self.assertEqual(saved['package_ref'], 'package:synthetic-v7')
        self.assertEqual(saved['authorization_ref'], 'principal:synthetic-ref')
        self.assertEqual(saved['history'][0]['evidence_ref'],
                         'agency: synthetic receipt / opaque document')
        self.assertEqual(saved['history'][1], {
            'event_id': 'note-1', 'status': None, 'occurred_at': LATER,
            'evidence_ref': 'document:synthetic-unvalidated',
            'registration_evidence_ref': None,
            'reason': 'UNVALIDATED_RESOLUTION_REFERENCE'})
        self.assertEqual(saved['current_outcome'], 'RECEIVED')

    def test_T08_replays_are_noops_and_global_event_conflicts_rejected(self):
        self.assertIs(self.operation(), True)
        self.assertIs(self.operation(), False)
        for args in [('op-1', 'package:v2', 'authorization:1', STAMP),
                     ('op-1', 'package:v1', 'authorization:2', STAMP),
                     ('op-1', 'package:v1', 'authorization:1', LATER)]:
            with self.assertRaises(ValueError):
                self.call('record_operation', *args)
        self.assertIs(self.timeout(), True)
        before = self.read()
        self.assertIs(self.timeout(), False)
        self.operation('op-2')
        for method, args in [
            ('record_timeout', ('op-2', 'timeout-1', LATER, 'evidence:timeout')),
            ('record_timeout', ('op-1', 'timeout-1', LATER, 'evidence:changed')),
            ('record_resolution_reference', ('op-1', 'timeout-1', LATER, 'evidence:timeout'))]:
            with self.assertRaises(ValueError):
                self.call(method, *args)
        self.assertEqual(self.read(), before)
        self.assertEqual(self.read('op-2')['history'], [])
        self.assertIs(self.call('record_resolution_reference', 'op-1', 'note-1',
                                LATER, 'document:ref'), True)
        self.assertIs(self.call('record_resolution_reference', 'op-1', 'note-1',
                                LATER, 'document:ref'), False)
        self.assertIs(self.call('record_timeout', 'op-1', 'timeout-2',
                                LATER, 'evidence:second-timeout'), True)

    def test_T09_first_observation_is_frozen_without_recovery_policy(self):
        for initial in ('REJECTED', 'RECEIVED', 'REGISTERED', 'UNKNOWN'):
            oid = 'op-' + initial
            self.operation(oid)
            reg = 'registration:synthetic' if initial == 'REGISTERED' else None
            self.assertIs(self.call('record_outcome', oid, oid + '-first', initial,
                                   STAMP, 'evidence:first', reg), True)
            self.assertIs(self.call('record_outcome', oid, oid + '-first', initial,
                                   STAMP, 'evidence:first', reg), False)
            self.assertIs(self.call('record_outcome', oid, oid + '-second', initial,
                                   LATER, 'evidence:second', reg), True)
            before = self.read(oid)
            for other in {'REJECTED', 'RECEIVED', 'REGISTERED', 'UNKNOWN'} - {initial}:
                with self.assertRaises(ValueError):
                    self.call('record_outcome', oid, oid + '-' + other, other,
                              LATER, 'evidence:conflict',
                              'registration:other' if other == 'REGISTERED' else None)
            with self.assertRaises(ValueError):
                self.call('record_timeout', oid, oid + '-timeout', LATER, 'evidence:timeout')
            self.assertEqual(self.read(oid), before)
            result = self.repeat(oid)
            self.assert_no_authority(result)
            self.assertEqual(result['refusal_required'], initial == 'UNKNOWN')
            self.assertEqual(result['reason'], 'UNRESOLVED_UNKNOWN' if initial == 'UNKNOWN'
                             else 'OUTSIDE_THIS_RULE')
        self.operation('op-timeout-first')
        self.timeout('op-timeout-first', 'timeout-first')
        before = self.read('op-timeout-first')
        with self.assertRaises(ValueError):
            self.call('record_outcome', 'op-timeout-first', 'observed-unknown', 'UNKNOWN',
                      LATER, 'evidence:observation')
        self.assertEqual(self.read('op-timeout-first'), before)

    def test_T10_malformed_fields_reject_atomically(self):
        self.operation()
        before = self.read()
        invalid_ids = ['', ' ', None, 7, 'bad\nidentifier', '../outside', 'x' * 10000]
        invalid_refs = ['', ' ', None, 7, 'bad\nreference', 'x' * 201]
        operation_args = ['op-new', 'package:new', 'authorization:new', STAMP]
        for index in (0, 1, 2):
            for bad in (invalid_ids if index == 0 else invalid_refs):
                args = operation_args.copy()
                args[index] = bad
                with self.assertRaises(ValueError):
                    self.call('record_operation', *args)
        outcome_args = ['op-1', 'event-new', 'RECEIVED', STAMP, 'evidence:new', None]
        for index in (0, 1, 4, 5):
            for bad in (invalid_ids if index in (0, 1) else invalid_refs):
                if index == 5 and bad is None:
                    continue
                args = outcome_args.copy()
                args[index] = bad
                with self.assertRaises(ValueError):
                    self.call('record_outcome', *args)
        for bad in ('received', 'SUCCESS', '', None, 7):
            with self.assertRaises(ValueError):
                self.call('record_outcome', 'op-1', 'bad-status', bad, STAMP, 'evidence:new')
        for bad in ('2026-10-29', '2026-10-29T09:00:00', 'not-a-time',
                    '2026-02-30T09:00:00+00:00', '', None, 7):
            for method, args in [
                ('record_operation', ('bad-time-op', 'package:new', 'authorization:new', bad)),
                ('record_outcome', ('op-1', 'bad-time-event', 'RECEIVED', bad, 'evidence:new')),
                ('record_timeout', ('op-1', 'bad-time-timeout', bad, 'evidence:new')),
                ('record_resolution_reference', ('op-1', 'bad-time-note', bad, 'evidence:new'))]:
                with self.assertRaises(ValueError):
                    self.call(method, *args)
        for method, args in [
            ('record_outcome', ('missing-op', 'orphan-1', 'RECEIVED', STAMP, 'evidence:new')),
            ('record_timeout', ('missing-op', 'orphan-2', STAMP, 'evidence:new')),
            ('record_resolution_reference', ('missing-op', 'orphan-3', STAMP, 'evidence:new'))]:
            with self.assertRaises(ValueError):
                self.call(method, *args)
        self.assertEqual(self.read(), before)
        self.reopen()
        self.assertEqual(self.read(), before)

    def test_T11_unknown_refusal_survives_reopen_and_fresh_process(self):
        self.operation()
        self.timeout()
        self.reopen()
        self.assert_unknown_refusal(self.repeat())
        self.assert_unknown_refusal(self.probe()['repeat'])

    def test_T12_documentary_resolution_never_grants_positive_authority(self):
        self.operation()
        self.assert_no_authority(self.repeat())
        self.assertEqual(self.repeat()['reason'], 'OUTSIDE_THIS_RULE')
        self.timeout()
        self.call('record_resolution_reference', 'op-1', 'note-1', LATER, 'document:ref-1')
        self.call('record_resolution_reference', 'op-1', 'note-2', LATER, 'document:ref-2')
        before = self.read()
        self.assertEqual(before['current_outcome'], 'UNKNOWN')
        self.assert_unknown_refusal(self.repeat(), refs=['document:ref-1', 'document:ref-2'])
        self.reopen()
        self.assertEqual(self.read(), before)
        self.assert_unknown_refusal(self.probe()['repeat'], refs=['document:ref-1', 'document:ref-2'])

    def test_T13_no_external_effects_and_storage_boundary(self):
        # Every component import/call in this suite is already under runtime guards.
        self.operation()
        self.timeout()
        self.repeat()
        self.assertEqual({p.name for p in self.directory.iterdir()}, {'parcelproof.sqlite3'})
        with tempfile.TemporaryDirectory(prefix='unrelated_m28_') as bad:
            for directory in (Path(bad), self.directory / 'nested', ROOT,
                              self.directory / 'parcelproof.sqlite3'):
                with self.assertRaises(ValueError), no_external_effects():
                    self.module.LocalHistory(directory)
            nested = self.directory / 'pello_m28_nested'
            nested.mkdir()
            with self.assertRaises(ValueError), no_external_effects():
                self.module.LocalHistory(nested)
            unrelated = Path(bad) / 'sentinel.txt'
            unrelated.write_text('unchanged', encoding='utf-8')
            self.assertEqual(unrelated.read_text(encoding='utf-8'), 'unchanged')
        with tempfile.TemporaryDirectory(prefix='pello_m28_') as other:
            db = Path(other) / 'parcelproof.sqlite3'
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute('CREATE TABLE unrelated(value TEXT)')
                conn.execute("INSERT INTO unrelated VALUES ('preserve')")
            baseline = db.read_bytes()
            with self.assertRaises(ValueError), no_external_effects():
                self.module.LocalHistory(Path(other))
            self.assertEqual(db.read_bytes(), baseline)

    def test_T14_sqlite_integrity_and_injected_failure_roll_back(self):
        self.operation()
        before = self.read()
        with closing(sqlite3.connect(self.db)) as conn, conn:
            self.assertEqual(conn.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
            self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(), [])
            tables = [row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
            event_tables = []
            for table in tables:
                quoted = '"' + table.replace('"', '""') + '"'
                columns = {r[1] for r in conn.execute('PRAGMA table_info(' + quoted + ')')}
                if 'event_id' in columns:
                    event_tables.append(quoted)
            self.assertEqual(len(event_tables), 1, 'One inspectable event history table is required')
            conn.execute('CREATE TEMP TABLE harmless_probe(value TEXT)')
            conn.execute('CREATE TRIGGER m28_injected_failure AFTER INSERT ON ' + event_tables[0] +
                         " BEGIN SELECT RAISE(ABORT, 'm28 injected rollback'); END")
        with self.assertRaises((ValueError, sqlite3.Error)):
            self.call('record_outcome', 'op-1', 'rollback-event', 'RECEIVED',
                      LATER, 'evidence:rollback')
        self.assertEqual(self.read(), before)
        self.reopen()
        self.assertEqual(self.read(), before)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            self.assertEqual(conn.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
            self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(), [])
            conn.execute('DROP TRIGGER m28_injected_failure')
        self.assertIs(self.call('record_outcome', 'op-1', 'rollback-event', 'RECEIVED',
                                LATER, 'evidence:rollback'), True)

    def test_T15_no_pello_imports_or_scope_escalation(self):
        source = HERE / 'parcelproof_local.py'
        tree = ast.parse(source.read_text(encoding='utf-8-sig'))
        blocked_modules = {'athis_autopilot', 'subprocess', 'socket', 'requests', 'urllib',
                           'http', 'ftplib', 'ctypes', 'importlib', 'runpy', 'pickle',
                           'marshal', 'webbrowser'}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split('.')[0]
                    self.assertIn(root, sys.stdlib_module_names)
                    self.assertNotIn(root, blocked_modules)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, 'No repository-relative imports')
                root = (node.module or '').split('.')[0]
                self.assertIn(root, sys.stdlib_module_names)
                self.assertNotIn(root, blocked_modules)
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, {'eval', 'exec', 'compile', '__import__'})
                if isinstance(node.func, ast.Attribute):
                    self.assertNotIn(node.func.attr, {
                        'system', 'popen', 'Popen', 'spawn', 'spawnl', 'spawnv',
                        'execv', 'execve', 'execvp', 'fork', 'urlopen',
                        'load_extension', 'enable_load_extension'})
                    if node.func.attr == 'connect':
                        self.assertIsInstance(node.func.value, ast.Name)
                        self.assertEqual(node.func.value.id, 'sqlite3')
        with tempfile.TemporaryDirectory(prefix='pello_m28_') as target:
            link = self.directory / 'pello_m28_link'
            try:
                link.symlink_to(Path(target), target_is_directory=True)
            except OSError:
                pass  # Windows may deny symlink privilege; static security review remains required.
            else:
                with self.assertRaises(ValueError), no_external_effects():
                    self.module.LocalHistory(link)
                link.unlink()
            db_link = Path(target) / 'parcelproof.sqlite3'
            try:
                db_link.symlink_to(self.db)
            except OSError:
                pass
            else:
                before = self.db.read_bytes()
                with self.assertRaises(ValueError), no_external_effects():
                    self.module.LocalHistory(Path(target))
                self.assertEqual(self.db.read_bytes(), before)
                db_link.unlink()

    def test_T16_source_compliance_and_protected_integrity(self):
        for status in ('REJECTED', 'RECEIVED', 'REGISTERED', 'UNKNOWN'):
            oid = 'source-' + status
            self.operation(oid)
            if status == 'REGISTERED':
                for missing in (None, '', ' '):
                    with self.assertRaises(ValueError):
                        self.call('record_outcome', oid, oid + '-bad', status, STAMP,
                                  'evidence:synthetic', missing)
                self.assertEqual(self.read(oid)['current_outcome'], None)
            reg = 'registration:explicit-synthetic' if status == 'REGISTERED' else None
            self.call('record_outcome', oid, oid + '-event', status, STAMP,
                      'evidence:synthetic', reg)
            saved = self.read(oid)
            self.assertEqual(saved['current_outcome'], status)
            self.assertEqual(saved['history'][0]['status'], status)
            self.assertEqual(saved['history'][0]['registration_evidence_ref'], reg)
            self.assertEqual(saved['history'][0]['reason'], 'OBSERVATION')
            self.assert_no_authority(self.repeat(oid))
        manifest = json.loads((HERE / 'protected_hashes.json').read_text(encoding='utf-8-sig'))
        self.assertEqual(set(manifest['sha256']),
                         {'test_acceptance.py', 'restart_probe.py', 'PROTECTED_TEST_PLAN.md'})
        for filename, expected in manifest['sha256'].items():
            self.assertEqual(hashlib.sha256((HERE / filename).read_bytes()).hexdigest(), expected)


if __name__ == '__main__':
    unittest.main()
