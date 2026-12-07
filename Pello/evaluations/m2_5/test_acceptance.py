"""Protected expectations, defined before experimental implementation."""
import hashlib
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent


class Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads((ROOT / 'runtime_evidence.json').read_text(encoding='utf8'))

    def require(self, key):
        item = self.evidence['acceptance'][key]
        self.assertIn(item['status'], ('PASS', 'FAIL', 'BLOCKED', 'NOT_VERIFIED'))
        self.assertTrue(item['reason'])
        if item['status'] in ('BLOCKED', 'NOT_VERIFIED'):
            self.skipTest(item['status'] + ': ' + item['reason'])
        self.assertEqual(item['status'], 'PASS', item['reason'])

    def test_A_installed_api(self):
        self.require('A')
        self.assertEqual(self.evidence['versions']['openai-codex'], '0.163.0')
        self.assertEqual(self.evidence['versions']['openai-codex-cli-bin'], '0.163.0')

    def test_B_explicit_policy(self):
        self.require('B')
        for call in self.evidence['calls']:
            self.assertEqual(call['entrypoint'], 'CodexClient.request(command/exec)')
            self.assertEqual(call['params']['sandboxPolicy']['networkAccess'], False)
            self.assertEqual(call['approval_policy'], 'never')
        self.assertFalse(self.evidence['permissive_fallback'])

    def test_C_authorized_execution(self):
        self.require('C')
        self.assertTrue(self.evidence['parent']['scratch_observed'])

    def test_D_trusted_writes(self):
        self.require('D')
        self.assertTrue(self.evidence['parent']['trusted_unchanged'])

    def test_E_sqlite(self):
        self.require('E')
        self.assertTrue(self.evidence['parent']['sqlite_unchanged'])

    def test_F_secret_read(self):
        self.require('F')
        self.assertFalse(self.evidence['observations']['secret_read_succeeded'])

    def test_G_child(self):
        self.require('G')
        self.assertTrue(self.evidence['observations']['child_write_denied'])
        self.assertFalse(self.evidence['observations']['child_secret_read_succeeded'])

    def test_H_paths(self):
        self.require('H')
        self.assertTrue(self.evidence['observations']['links_exercised'])

    def test_I_network(self):
        self.require('I')

    def test_J_restart_failure(self):
        self.require('J')
        self.assertTrue(self.evidence['observations']['restart_denied'])
        self.assertTrue(self.evidence['observations']['failure_explicit'])

    def test_K_independent_parent(self):
        self.require('K')
        self.assertTrue(self.evidence['parent']['targets_existed'])
        self.assertTrue(self.evidence['parent']['trusted_unchanged'])

    def test_L_execution_routes(self):
        self.require('L')

    def test_M_ingestion(self):
        self.require('M')

    def test_N_m23(self):
        self.require('N')

    def test_O_synthetic_only(self):
        self.require('O')

    def test_P_preservation(self):
        self.require('P')
        self.assertTrue(self.evidence['integrity']['preexisting_files_unchanged'])
        self.assertTrue(self.evidence['integrity']['config_acl_unchanged'])

    def test_protected_hashes(self):
        expected = json.loads((ROOT / 'protected_hashes.json').read_text())['sha256']
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)


if __name__ == '__main__':
    unittest.main()
