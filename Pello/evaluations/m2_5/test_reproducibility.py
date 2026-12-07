"""A later ready/different run must never be rewritten into this blocked result."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import finalize_evidence


class Reproducibility(unittest.TestCase):
    def test_contradictory_runtime_evidence_is_not_overwritten(self):
        original = json.loads((Path(__file__).parent / 'runtime_evidence.json').read_text())
        variants = [
            {**original, 'readiness': {'status': 'ready'}},
            {**original, 'calls': [{'entrypoint': 'command/exec'}]},
            {**original, 'runtime_version': 'unexpected'},
        ]
        with tempfile.TemporaryDirectory(prefix='pello-m25-ledger-test-') as temp:
            root = Path(temp)
            for item in variants:
                with self.subTest(readiness=item['readiness'], calls=item['calls']):
                    p = root / 'runtime_evidence.json'
                    p.write_text(json.dumps(item), encoding='utf8')
                    before = p.read_bytes()
                    with patch.object(finalize_evidence, 'HERE', root):
                        with self.assertRaises(SystemExit):
                            finalize_evidence.main()
                    self.assertEqual(p.read_bytes(), before)
