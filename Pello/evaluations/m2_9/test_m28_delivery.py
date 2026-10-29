"""Protected Core-worker wrapper. Import the unchanged M2.8 class exactly once.

The parent exercises the delivered clean-workspace component. The fixed child
probe uses a protected duplicate with the exact same reviewed component hash.
Only the existing trusted verification_worker may execute this wrapper.
"""
import hashlib
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
WORKSPACE = Path.cwd().resolve()
PINS = {
    'parcelproof_local.py': '1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb',
    'test_acceptance.py': '9b171f9680bc9cf10f576d372bca3a0043e7a1beb6ea9e63f1fa4b1cfe4698be',
    'restart_probe.py': '3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77',
    'PROTECTED_TEST_PLAN.md': 'b66efab102f1901f0ac77dd64fa701864160d12b35f096eceb5a971e384b26c2',
    'protected_hashes.json': 'd07bddb9250bae00c6abd8a4551ebd0b7766f549af63ca6c7c27f852aaa6aba9',
}


def digest(path):
    assert path.is_file() and not path.is_symlink(), str(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_files():
    assert WORKSPACE.name == 'workspace'
    assert WORKSPACE.parent.name.startswith('pello-verify-')
    component = WORKSPACE / 'evaluations/m2_8/parcelproof_local.py'
    assert digest(component) == PINS['parcelproof_local.py']
    protected = HERE / 'evaluations/m2_8'
    for name, expected in PINS.items():
        assert digest(protected / name) == expected, name
    assert not list(HERE.rglob('__init__.py'))
    assert not list(WORKSPACE.rglob('__init__.py'))
    files = {p.relative_to(WORKSPACE).as_posix() for p in WORKSPACE.rglob('*') if p.is_file()}
    assert files == {'PRODUCT.md', '.gitignore', 'ARTIFACT.json',
                     'evaluations/m2_8/parcelproof_local.py'}, files
    receipt = json.loads((WORKSPACE / 'ARTIFACT.json').read_text(encoding='utf-8'))
    assert receipt['artifact'] == 'M2.8 parcelproof_local'
    assert receipt['sha256'] == {'evaluations/m2_8/parcelproof_local.py': PINS['parcelproof_local.py']}
    assert receipt['protected_sha256'] == PINS
    assert receipt['pre_existing'] is True
    assert receipt['execution_authorized'] is False
    assert receipt['evidence_class'] == 'TESTED WITH MOCKS'
    return {str(p): digest(p) for directory in (WORKSPACE, HERE)
            for p in directory.rglob('*') if p.is_file()}


# Discovery prepends acceptance. Put only the actual clean workspace first;
# namespace packages then find the original test in protected acceptance while
# resolving the component from the delivered workspace, without __file__ edits.
BEFORE = validate_files()
sys.path.insert(0, str(WORKSPACE))
from evaluations.m2_8.test_acceptance import ParcelProofLocalAcceptance


class GuardedDeliverySuite(unittest.TestSuite):
    def run(self, result, debug=False):
        original = sys.modules[ParcelProofLocalAcceptance.__module__]
        assert Path(original.__file__).resolve() == HERE / 'evaluations/m2_8/test_acceptance.py'
        assert validate_files() == BEFORE
        try:
            return super().run(result, debug=debug)
        finally:
            component = sys.modules['evaluations.m2_8.parcelproof_local']
            assert Path(component.__file__).resolve() == WORKSPACE / 'evaluations/m2_8/parcelproof_local.py'
            assert validate_files() == BEFORE


def load_tests(loader, tests, pattern):
    # Imported classes retain their original __module__; wrapper module fixtures
    # would never execute. This real suite guard surrounds every original test
    # without changing test IDs, counts, methods, result handling or provenance.
    return GuardedDeliverySuite([loader.loadTestsFromTestCase(ParcelProofLocalAcceptance)])
