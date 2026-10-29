"""Fixed-artifact adapter for the EXISTING Core pipeline; never a code generator.

Runtime requires the separate exact-code security gate. No SDK calls are made.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
from contextlib import closing, contextmanager
from uuid import uuid4

from athis_autopilot.pipeline import IncrementalPipeline
from athis_autopilot.pipeline_contracts import PipelinePolicy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M28 = ROOT / 'evaluations/m2_8'
PID = 'm29-fixed-artifact'
HANDOFF = 'M2.9 separate Reviewer handoff; no approval yet'
COMPONENT = 'evaluations/m2_8/parcelproof_local.py'
_PINS = {
    'parcelproof_local.py': '1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb',
    'test_acceptance.py': '9b171f9680bc9cf10f576d372bca3a0043e7a1beb6ea9e63f1fa4b1cfe4698be',
    'restart_probe.py': '3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77',
    'PROTECTED_TEST_PLAN.md': 'b66efab102f1901f0ac77dd64fa701864160d12b35f096eceb5a971e384b26c2',
    'protected_hashes.json': 'd07bddb9250bae00c6abd8a4551ebd0b7766f549af63ca6c7c27f852aaa6aba9',
}


def digest(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or not path.is_file():
        raise ValueError('Expected an exact regular reviewed artifact')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pins():
    return dict(_PINS)


@contextmanager
def _initial_git_policy():
    values = {'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'core.autocrlf', 'GIT_CONFIG_VALUE_0': 'false'}
    previous = {key: os.environ.get(key) for key in values}
    try:
        os.environ.update(values)
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def check_inputs():
    for name, expected in _PINS.items():
        if digest(M28 / name) != expected:
            raise ValueError('M2.8 artifact requires new review: ' + name)
    for name, expected in json.loads((HERE / 'protected_hashes.json').read_text(encoding='utf8'))['sha256'].items():
        if digest(HERE / name) != expected:
            raise ValueError('M2.9 protected definition changed: ' + name)
    return pins()


def _container(directory):
    directory = Path(directory)
    if directory.is_symlink() or directory.is_junction() or not directory.is_dir():
        raise ValueError('Existing disposable directory required')
    directory = directory.resolve()
    if directory.parent != Path(tempfile.gettempdir()).resolve() or not directory.name.startswith('pello_m29_'):
        raise ValueError('Expected direct disposable pello_m29_* temp directory')
    return directory


def receipt():
    return {'artifact': 'M2.8 parcelproof_local', 'sha256': {COMPONENT: _PINS['parcelproof_local.py']},
            'protected_sha256': pins(), 'source_sha256': digest(ROOT / 'evidence/phase3c3/heldout-i-spec.md'),
            'requirements': ['timeout UNKNOWN', 'durable linked history', 'refuse unresolved repeat; no automatic retry'],
            'pre_existing': True, 'execution_authorized': False, 'evidence_class': 'TESTED WITH MOCKS',
            'limitations': ['No SDK generation or autonomous correction', 'Separate reasoning is not authenticated production review',
                            'No external execution; no arbitrary-code confinement; C13 completion unchanged']}


def check_prepared(core, pid):
    check_inputs()
    _container(core.root.parent)
    if pid != PID:
        raise ValueError('This adapter supports only the fixed verification project')
    folder = core.folder(pid)
    suite = folder / 'acceptance/local'
    for name, expected in _PINS.items():
        if digest(suite / 'evaluations/m2_8' / name) != expected:
            raise ValueError('Protected M2.8 copy changed')
    if digest(suite / 'test_m28_delivery.py') != digest(HERE / 'test_m28_delivery.py'):
        raise ValueError('Protected delivery wrapper changed')
    for path in suite.rglob('*'):
        if path.is_symlink() or path.is_junction():
            raise ValueError('Protected suite links prohibited')
    workspace = folder / 'workspace'
    component, record = workspace / COMPONENT, workspace / 'ARTIFACT.json'
    if component.exists() or record.exists():
        if digest(component) != _PINS['parcelproof_local.py'] or json.loads(record.read_text(encoding='utf8')) != receipt():
            raise ValueError('Delivered implementation or registration drift')


class FixedBackend:
    """Declared fixture backend: fixed plan/materializer and real Reviewer handoff."""
    def __init__(self):
        self.calls = []
        self.core = None

    def capabilities(self):
        # Required fixture schema for Core's existing model router, NOT real
        # account authentication/model availability. No model is invoked.
        return {'authenticated': True, 'models': {'gpt-6-luna': ['low', 'medium'], 'gpt-6.1-sol': ['low', 'medium', 'high']},
                'remaining_percent': 100, 'at': 'M2.9 synthetic adapter metadata; no SDK authentication'}

    def prepare(self, **kwargs):
        thread = 'm29-local-adapter-' + kwargs['role'] + '-' + uuid4().hex
        kwargs['thread_file'].write_text(thread, encoding='utf8')
        return {'status': 'ready', 'thread_id': thread}

    def run(self, **kwargs):
        role = kwargs['role']
        self.calls.append(role)
        check_prepared(self.core, PID)
        workspace = self.core.folder(PID) / 'workspace'
        if kwargs['workspace'].resolve() != workspace.resolve():
            raise ValueError('Unexpected artifact destination')
        data = json.loads(kwargs['prompt'].split('PIPELINE CONTEXT (JSON):\n', 1)[1])
        if role == 'planner':
            payload = {'project_id': PID, 'architecture': ['Reviewed fixed artifact; actual Core verifier and checkpoint'],
                       'tasks': [{'task_id': 'LOCAL-CHECK', 'objective': 'Verify and deliver existing reviewed local artifact',
                                  'implementation_instruction': 'Materialize only the exact registered M2.8 component and receipt; generate no business code.'}],
                       'reasoning_summary': 'Deterministic adapter registration, not model reasoning'}
        elif role == 'executor':
            target = workspace / COMPONENT
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(M28 / 'parcelproof_local.py', target)
            (workspace / 'ARTIFACT.json').write_text(json.dumps(receipt(), indent=2), encoding='utf8')
            check_prepared(self.core, PID)
            payload = {'project_id': PID, 'task_id': 'LOCAL-CHECK', 'execution_summary': 'Imported pre-existing reviewed artifact; no code generation',
                       'files_modified': [COMPONENT, 'ARTIFACT.json'], 'errors': [], 'evidence_paths': []}
        elif role == 'reviewer':
            kwargs['out_dir'].mkdir(parents=True, exist_ok=True)
            request = {'scope': 'local separate reasoning, not authenticated SDK/production review',
                       'thread_id': kwargs['thread_file'].read_text(encoding='utf8'), 'context': data,
                       'source_and_test_pins': pins(), 'expected_response': str(kwargs['out_dir'] / 'codex_result.json')}
            (kwargs['out_dir'] / 'review_request.json').write_text(json.dumps(request, indent=2), encoding='utf8')
            raise SystemExit(HANDOFF)
        else:
            raise ValueError('Unsupported adapter role')
        raw = {'status': 'completed', 'thread_id': kwargs['thread_file'].read_text(encoding='utf8'),
               'turn_id': 'm29-fixed-adapter-' + uuid4().hex, 'final_response': json.dumps(payload), 'usage': None}
        kwargs['out_dir'].mkdir(parents=True, exist_ok=True)
        (kwargs['out_dir'] / 'codex_result.json').write_text(json.dumps(raw), encoding='utf8')
        return raw


def setup(directory, *, failing=False):
    directory = _container(directory)
    check_inputs()
    if type(failing) is not bool:
        raise ValueError('Explicit boolean required')
    suite = directory / 'input/suites/local'
    nested = suite / 'evaluations/m2_8'
    nested.mkdir(parents=True, exist_ok=False)
    for name in _PINS:
        shutil.copyfile(M28 / name, nested / name)
    shutil.copyfile(HERE / 'test_m28_delivery.py', suite / 'test_m28_delivery.py')
    if failing:
        shutil.copyfile(HERE / 'negative_fixture.txt', suite / 'test_m29_negative.py')
    spec = directory / 'input/SPEC.md'
    spec.write_text('Controlled local verification of an EXISTING M2.8 artifact. No C13 completion, SDK generation or external authorization.\n'
                    + (ROOT / 'evidence/phase3c3/heldout-i-spec.md').read_text(encoding='utf8'), encoding='utf8')
    manifest = {'architecture_constraints': ['Fixed hash-reviewed artifact only; no arbitrary generated execution',
                  'No external effects; no production scope ingestion; C13 dependencies unchanged',
                  'Separate local Reviewer is not OS/production authentication'], 'tools': [],
                'increments': [{'task_id': 'LOCAL-CHECK', 'specification': 'Materialize and verify the existing M2.8 local prototype, not C13 W05 completion.',
                   'inputs': ['Registered fixed M2.8 component and protected tests'], 'outputs': ['Verified component and immutable artifact receipt'],
                   'components': [COMPONENT, 'ARTIFACT.json'], 'acceptance_criteria': ['All original 16 protected cases pass', 'Separate review and real Core checkpoint'],
                   'depends_on': [], 'suite': 'local', 'expected_tests': 17 if failing else 16, 'risk': 'routine'}]}
    path = directory / 'input/manifest.json'
    path.write_text(json.dumps(manifest), encoding='utf8')
    backend = FixedBackend()
    core = IncrementalPipeline(directory / 'runtime', backend=backend)
    # The native initial checkpoint and later artifact checkpoint must start
    # with the same byte-preserving policy. Scope the environment overlay only
    # to Core registration; no Core method/result or global config is patched.
    with _initial_git_policy():
        pid = core.create_pipeline(spec, directory / 'input/suites', path, project_id=PID,
                                   policy=PipelinePolicy(max_attempts=1, max_turns=3))
    # This disposable delivery repository must preserve the exact reviewed bytes
    # in Git blobs as well as its working tree. No global Git config is changed.
    subprocess.run(['git', 'config', 'core.autocrlf', 'false'], cwd=core.folder(pid) / 'workspace',
                   shell=False, check=True, capture_output=True, timeout=10)
    backend.core = core
    check_prepared(core, pid)
    return core, pid, backend


def run_to_review(core, pid):
    check_prepared(core, pid)
    try:
        result = core.run_pipeline(pid)
    except SystemExit as exc:
        if str(exc) != HANDOFF:
            raise
        check_prepared(core, pid)
        result = core.pipeline_report(pid)
    return result


def reconstruct(root, pid):
    """Read existing native records without migrations, state transitions or writes."""
    root = Path(root).resolve()
    _container(root.parent)
    if root.name != 'runtime' or pid != PID:
        raise ValueError('Unexpected fixed Core identity')
    with closing(sqlite3.connect('file:' + (root / 'jobs.sqlite3').as_posix() + '?mode=ro', uri=True)) as cx:
        cx.row_factory = sqlite3.Row
        one = lambda table: dict(cx.execute('SELECT * FROM ' + table + ' WHERE ' + ('id' if table == 'pello_projects' else 'project_id') + '=?', (pid,)).fetchone())
        many = lambda table, order: [dict(r) for r in cx.execute('SELECT * FROM ' + table + ' WHERE project_id=? ORDER BY ' + order, (pid,))]
        exchanges = many('pello_pipeline_exchanges', 'seq')
        for row in exchanges:
            row['payload'] = json.loads(row['payload'])
        return {'project': one('pello_projects'), 'config': one('pello_pipeline_projects'),
                'tasks': many('pello_tasks', 'position'), 'attempts': many('pello_pipeline_attempts', 'rowid'),
                'exchanges': exchanges, 'operations': many('pello_pipeline_operations', 'rowid'),
                'checkpoints': many('pello_pipeline_checkpoints', 'rowid'), 'sessions': many('pello_sessions', 'role')}
