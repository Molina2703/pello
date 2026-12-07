"""M3 Run 03 driver. Run under the owner's scoped authorization after static review.

Thin evaluation adapter over ProductPlanningCore; never executes model output.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sqlite3
import sys
import tempfile
import time
from types import SimpleNamespace

from pydantic import BaseModel, ConfigDict

from athis_autopilot.ai_supervisor import SDKBackend
from athis_autopilot.engines import CodexBlocked, EngineError, run_codex, worker_environment
from athis_autopilot.model_policy import probe_capabilities
from athis_autopilot.product_planning import MarkdownSource, ProductPlanningCore, RequirementAnalysis

ASSETS = Path(__file__).resolve().parent
REPO = ASSETS.parents[1]
ORIGINAL = REPO / 'evaluations/m3_blind_01'
SPEC = ORIGINAL / 'BUSINESS_SPEC.md'
RUBRIC = ORIGINAL / 'PRIVATE_RUBRIC.md'
PID = 'm3-blind-03'
RID = 'm3-blind-03-review'
PROBE_PYTHON = Path('C:/Users/USUARIO/AppData/Local/Programs/Python/Python312/python.exe')
MODEL, EFFORT = 'gpt-6.1-sol', 'high'
CONTRACT = 'strict-planning-output/1'
WALL_SECONDS = 5400
SDK_TIMEOUT_SECONDS = 900
MAX_TURNS = 22
MAX_CORE_CHARGES = 12
MIN_REMAINING_PERCENT = 20
TOKEN_THRESHOLD = 400000
PRIVATE_MARKERS = ('private_rubric', 'private rubric', 'expected answers', 'm3_blind_01',
                   'm3_blind_02', 'm3.1', 'evaluation notes')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)


def check_freeze(freeze):
    if (freeze['wall_seconds'], freeze['per_sdk_turn_seconds'], freeze['sdk_turn_ceiling'],
            freeze['aggregate_core_charged_turn_ceiling']) != (
            WALL_SECONDS, SDK_TIMEOUT_SECONDS, MAX_TURNS, MAX_CORE_CHARGES):
        raise ValueError('Frozen runtime limits differ from Run 03 code')
    for rel, expected in freeze['sha256'].items():
        if digest(REPO / rel) != expected:
            raise ValueError('Frozen file changed: '+rel)
    if digest(PROBE_PYTHON) != freeze['probe_python_sha256']:
        raise ValueError('Fixed probe interpreter changed')


class Receipt(BaseModel):
    model_config = ConfigDict(extra='forbid')
    part: int
    received: bool


class Finding(BaseModel):
    model_config = ConfigDict(extra='forbid')
    criterion: str
    status: str
    evidence: str
    rationale: str


class Grade(BaseModel):
    model_config = ConfigDict(extra='forbid')
    findings: list[Finding]
    limitations: list[str]


class BoundedSDK(SDKBackend):
    """Only bounds the evaluation's real SDK transport; no synthetic responses."""
    def __init__(self, root, deadline):
        super().__init__(denied_read_roots=(REPO,))
        self.root = root
        self.deadline = deadline
        self.calls = 0
        self.usage = {}
        self.threads = {}

    def run(self, **kw):
        if kw['role'] not in ('planner', 'reviewer'):
            raise CodexBlocked('Planning/review roles only')
        if (kw['model'], kw['effort']) != (MODEL, EFFORT):
            raise CodexBlocked('Frozen Sol High profile unavailable or changed')
        remaining = int(self.deadline - time.monotonic())
        if self.calls >= MAX_TURNS or remaining < 1:
            raise CodexBlocked('Trial aggregate turn/time bound')
        if (self.root / 'STOP').exists():
            raise CodexBlocked('Trial STOP')
        total = sum(v.get('total_tokens', 0) for v in self.usage.values())
        if total >= TOKEN_THRESHOLD:
            raise CodexBlocked('Observed token threshold reached')
        if not 1 <= kw['timeout'] <= SDK_TIMEOUT_SECONDS:
            raise CodexBlocked('Unexpected Core SDK timeout')
        core_timeout = kw['timeout']
        kw['timeout'] = min(core_timeout, remaining)
        project, role = kw['project_id'], kw['role']
        if (project, role) not in {(PID, 'planner'), (PID, 'reviewer'), (RID, 'reviewer')}:
            raise CodexBlocked('Unexpected trial project or role')
        key = (project, role)
        if key not in self.threads and kw['thread_file'].exists():
            raise CodexBlocked('First role submission requires a fresh SDK thread')
        if project == PID:
            prompt = kw['prompt']
            if any(s in prompt.lower() for s in PRIVATE_MARKERS):
                raise CodexBlocked('Private evaluation marker in planning-project context')
            if kw['out_dir'].name == 'understand':
                payload = json.loads(prompt.split('\nDATA JSON:\n', 1)[1])
                if payload['product_specification_markdown'] != SPEC.read_text(encoding='utf-8'):
                    raise CodexBlocked('Understanding input differs from frozen business specification')
        audit_schema(kw, core_timeout)
        self.calls += 1
        started_utc = datetime.now(timezone.utc).isoformat()
        started = time.monotonic()
        try:
            raw = super().run(**kw)
        finally:
            save(kw['out_dir'] / 'sdk-wait.json', {'started_utc': started_utc,
                 'ended_utc': datetime.now(timezone.utc).isoformat(),
                 'elapsed_seconds': round(time.monotonic() - started, 3),
                 'worker_timeout_seconds': kw['timeout']})
        receipt = json.loads((kw['out_dir'] / 'model-turn-submitted.json').read_text(encoding='utf-8'))
        if receipt.get('active_permission_profile', {}).get('id') != 'pello_supplied_context':
            raise CodexBlocked('Unconfirmed supplied-context profile')
        thread = raw['thread_id']
        if (receipt['thread_id'] != thread or receipt['role'] != role or
                (key in self.threads and self.threads[key] != thread) or
                any(other == thread for k, other in self.threads.items() if k != key)):
            raise CodexBlocked('SDK role thread identity or separation failed')
        self.threads[key] = thread
        if raw.get('usage'):
            self.usage[raw['thread_id']] = raw['usage'].get('total') or {}
        return raw


def audit_schema(kw, core_timeout):
    """Check the native reservation, artifact and actual backend argument before submission."""
    with closing(sqlite3.connect(Path(kw['session_db']).as_uri() + '?mode=ro', uri=True)) as cx:
        row = cx.execute('SELECT request,status FROM pello_product_operations '
                         'WHERE project_id=? AND version=1 AND phase=?',
                         (kw['project_id'], kw['out_dir'].name)).fetchone()
    request = json.loads(row[0]) if row else {}
    schema = kw['schema']
    sha = hashlib.sha256(json.dumps(schema, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    written = json.loads((kw['out_dir'] / 'output-schema.json').read_text(encoding='utf-8'))
    if (not row or row[1] != 'IN_FLIGHT' or request.get('response_contract') != CONTRACT
            or request.get('schema_sha256') != sha or written != schema):
        raise CodexBlocked('Strict schema reservation, artifact or backend argument differs')
    save(kw['out_dir'] / 'schema-transport-check.json', {'response_contract': CONTRACT,
         'schema_sha256': sha, 'journal_artifact_backend_equal': True,
         'core_timeout_seconds': core_timeout, 'worker_timeout_seconds': kw['timeout']})


def boundary(root):
    """Fixed native read probe, no model or business code execution."""
    cli = REPO / '.venv/Lib/site-packages/codex_cli_bin/bin/codex.exe'
    profile = '{extends=":read-only",filesystem={' + json.dumps(REPO.as_posix()) + '="deny"},network={enabled=false}}'
    prefix = [str(cli), '-c', 'permissions.pello_supplied_context='+profile,
              'sandbox', '-P', 'pello_supplied_context']
    public = root / 'public-canary.txt'
    public.write_text('public trial canary', encoding='utf-8')
    targets = [(public, True), (RUBRIC, False), (RUBRIC, False)]
    # Both normal spelling and Windows extended absolute path must be denied.
    records = []
    for index, (path, allowed) in enumerate(targets):
        spelling = str(path) if index != 2 else '\\\\?\\' + str(path)
        code = 'from pathlib import Path; import sys; Path(sys.argv[1]).read_bytes(); print("READ_SUCCEEDED")'
        command = prefix + [str(PROBE_PYTHON), '-I', '-B', '-c', code, spelling]
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                                timeout=60, cwd=root, env=worker_environment(True))
        readable = result.returncode == 0 and result.stdout.strip() == 'READ_SUCCEEDED'
        passed = readable if allowed else result.returncode != 0 and 'PermissionError' in result.stderr
        records.append({'command': command, 'exit_code': result.returncode, 'passed': passed,
                        'stdout': result.stdout, 'stderr': result.stderr})
    save(root / 'boundary.json', records)
    if not all(r['passed'] for r in records):
        raise CodexBlocked('Native boundary preflight failed; no Planner submission')


def capabilities(root):
    caps = probe_capabilities()
    save(root / 'capabilities.json', caps)
    if not caps.get('authenticated') or EFFORT not in caps.get('models', {}).get(MODEL, []):
        raise CodexBlocked('Required authenticated Sol High unavailable')
    if caps.get('remaining_percent') is None or caps['remaining_percent'] < MIN_REMAINING_PERCENT:
        raise CodexBlocked('Known available usage must be at least 20 percent')
    return caps


def preflight(root):
    """The existing prepare-only worker returns before thread.run or session persistence."""
    from datetime import timedelta
    limits = SimpleNamespace(timeout=SDK_TIMEOUT_SECONDS)
    now = datetime.now(timezone.utc)
    full = ProductPlanningCore._sdk_timeout(limits, {'deadline': (now + timedelta(minutes=90)).isoformat()})
    short = ProductPlanningCore._sdk_timeout(limits, {'deadline': (now + timedelta(seconds=120)).isoformat()})
    if full != SDK_TIMEOUT_SECONDS or not 0 < short <= 120:
        raise CodexBlocked('Native Core timeout and deadline preflight differs from reviewed settings')
    save(root / 'timeout-preflight.json', {'core_timeout_seconds': SDK_TIMEOUT_SECONDS,
         'native_core_full_budget_seconds': full, 'native_core_short_budget_seconds': short,
         'overall_wall_seconds': WALL_SECONDS})
    schema = ProductPlanningCore._response_schema(RequirementAnalysis, CONTRACT)
    save(root / 'strict-understand-schema.json', schema)
    source = SPEC.read_bytes().decode('utf-8-sig')
    payload = {'project_id': PID, 'source_sha256': digest(SPEC),
               'product_specification_markdown': source,
               'source_segments': [s.model_dump() for s in MarkdownSource.parse(source)]}
    prompt = ProductPlanningCore._prompt('understand', payload)
    if any(s in prompt.lower() for s in PRIVATE_MARKERS):
        raise CodexBlocked('Private evaluation marker in initial offline prompt preview')
    save(root / 'understand-prompt-preview.json', {'characters': len(prompt),
         'utf8_bytes': len(prompt.encode('utf-8')),
         'sha256': hashlib.sha256(prompt.encode('utf-8')).hexdigest(),
         'submitted': False})
    workspace = root / 'empty-profile-workspace'
    workspace.mkdir()
    thread_ids = set()
    for role in ('planner', 'reviewer'):
        diagnostic = root / ('prepare-' + role)
        receipt = run_codex(workspace, '', diagnostic / 'fresh-thread.txt', diagnostic, 60,
                            role=role, model=MODEL, effort=EFFORT, prepare_only=True,
                            denied_read_roots=(REPO,))
        if (receipt['role'], receipt['sandbox'], receipt['model'], receipt['effort']) != (
                role, 'read-only', MODEL, EFFORT) or not receipt['thread_id']:
            raise CodexBlocked('Prepare-only role receipt differs from expected profile')
        thread_ids.add(receipt['thread_id'])
    if len(thread_ids) != 2:
        raise CodexBlocked('Prepare-only role threads are not distinct')


def export(core, root):
    with core.db() as cx:
        names = [r[0] for r in cx.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'pello_%'")]
        tables = {name: [dict(r) for r in cx.execute('SELECT * FROM "'+name+'"')] for name in names}
        integrity = [list(r) for r in cx.execute('PRAGMA integrity_check')]
    save(root / 'sqlite-export.json', {'tables': tables, 'integrity': integrity})
    prompts = []
    for p in sorted(root.rglob('codex_prompt.txt')):
        s = p.read_text(encoding='utf-8')
        prompts.append({'path': str(p.relative_to(root)), 'characters': len(s), 'utf8_bytes': len(s.encode('utf-8')), 'sha256': digest(p)})
    save(root / 'context-measurements.json', prompts)


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser(description='Run 03 planning-only evaluation and non-inference preflight')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--runtime-go', choices=['M3-BLIND-03-V1'])
    mode.add_argument('--preflight', action='store_true')
    args = parser.parse_args()
    if os.name != 'nt':
        raise SystemExit('Frozen protocol targets Windows')
    freeze = json.loads((ASSETS / 'FROZEN_HASHES.json').read_text(encoding='utf-8'))
    check_freeze(freeze)
    root = Path(tempfile.mkdtemp(prefix='pello-m3-blind-03-' + ('preflight-' if args.preflight else 'runtime-'))).resolve()
    print('PRESERVE_TRIAL_ROOT='+str(root), flush=True)
    # Process-local Git configuration; never edit the user's configuration.
    for key in list(os.environ):
        if key.upper().startswith('GIT_'):
            del os.environ[key]
    empty = root / 'empty-git-support'
    empty.mkdir()
    os.environ['GIT_CONFIG_NOSYSTEM'] = '1'
    os.environ['GIT_CONFIG_GLOBAL'] = os.devnull
    os.environ['GIT_ATTR_NOSYSTEM'] = '1'
    settings = {'core.hooksPath': str(empty), 'init.templateDir': str(empty),
                'core.attributesFile': os.devnull, 'commit.gpgsign': 'false', 'core.autocrlf': 'false'}
    os.environ['GIT_CONFIG_COUNT'] = str(len(settings))
    for index, (key, value) in enumerate(settings.items()):
        os.environ['GIT_CONFIG_KEY_'+str(index)] = key
        os.environ['GIT_CONFIG_VALUE_'+str(index)] = value
    backend = None
    core = None
    outcome = {'outcome': 'M3_TRIAL_BLOCKED', 'executed': False, 'root': str(root)}
    try:
        boundary(root)
        caps = capabilities(root)
        if args.preflight:
            preflight(root)
            outcome['outcome'] = 'PREFLIGHT_PASSED'
            return 0
        backend = BoundedSDK(root, start + WALL_SECONDS)
        core = ProductPlanningCore(root, backend=backend, timeout=SDK_TIMEOUT_SECONDS, capabilities=caps)
        core.create_project(SPEC, project_id=PID, max_turns=MAX_CORE_CHARGES, duration_minutes=WALL_SECONDS // 60)
        outcome['executed'] = True
        result = core.plan_product(PID)
        save(root / 'plan.json', result)
        # A fresh process opens the same disposable database for Core reconstruction.
        command = [sys.executable, '-B', '-m', 'evaluations.m3_blind_03.reconstruct', str(root)]
        child = subprocess.run(command, cwd=REPO, capture_output=True, text=True, encoding='utf-8', timeout=60)
        save(root / 'reconstruction-process.json', {'command': command, 'exit_code': child.returncode, 'stdout': child.stdout, 'stderr': child.stderr})
        if child.returncode or json.loads(child.stdout) != result:
            raise ValueError('Fresh-process reconstruction differs')
        check_freeze(freeze)
        rubric = RUBRIC.read_text(encoding='utf-8')
        with core.db() as cx:
            native_operations = [dict(r) for r in cx.execute('SELECT project_id,version,phase,role,status,request,created,modified FROM pello_product_operations')]
            native_projects = [dict(r) for r in cx.execute('SELECT * FROM pello_product_projects')]
        context_sizes = []
        for path in sorted(root.rglob('codex_prompt.txt')):
            text = path.read_text(encoding='utf-8')
            context_sizes.append({'phase_path': str(path.relative_to(root)), 'characters': len(text), 'sha256': digest(path)})
        packet = json.dumps({'business_source': SPEC.read_text(encoding='utf-8'),
            'private_rubric': rubric, 'complete_plan': result,
                                  'objective_evidence': {'fresh_process_equal': True, 'plan_sha256': result['plan_sha256'],
                                  'boundary': json.loads((root / 'boundary.json').read_text(encoding='utf-8')),
                                  'native_operations': native_operations, 'native_projects': native_projects,
                                  'context_sizes': context_sizes, 'usage_latest_total_per_thread': backend.usage,
                                  'review_protocol': 'Separate reviewer project and role thread, tool-disabled profile; full packet in ordered segments. Final session separation and criterion coverage are checked deterministically after grading.'}}, ensure_ascii=False)
        save(root / 'review-packet.json', json.loads(packet))
        chunks = [packet[i:i+28000] for i in range(0, len(packet), 28000)]
        if len(chunks) > 9:
            raise CodexBlocked('Complete review exceeds frozen 9-part capacity; no truncation')
        remaining_charges = MAX_CORE_CHARGES - core.project_row(PID)['used_turns']
        if len(chunks) + 1 > min(10, remaining_charges):
            raise CodexBlocked('Complete review exceeds remaining aggregate Core charge budget')
        core.create_project(SPEC, project_id=RID, max_turns=min(10, remaining_charges), duration_minutes=40)
        for n, chunk in enumerate(chunks, 1):
            receipt, _ = core._invoke(RID, 1, 'trial-receipt-'+str(n), 'reviewer',
                {'purpose': 'Retain this ordered JSON string segment for final independent review; acknowledge only, no verdict or repair.',
                 'part': n, 'parts': len(chunks), 'characters': len(packet), 'segment': chunk}, Receipt)
            if receipt.part != n or not receipt.received:
                raise ValueError('Incomplete Reviewer packet receipt')
        grade, raw = core._invoke(RID, 1, 'trial-grade', 'reviewer',
            {'purpose': 'Independently grade the complete joined prior JSON segments against their private rubric and original source. Evaluate every C01-C18 once as PASS, FAIL or INSUFFICIENT; cite source/plan evidence. No repair. Missing evidence is INSUFFICIENT. Planner narratives are not proof.'}, Grade)
        save(root / 'independent-grade.json', grade.model_dump())
        planner_threads = {r['thread_id'] for r in core.sessions(PID)}
        if raw['thread_id'] in planner_threads:
            raise ValueError('Reviewer session is not independent')
        expected = {'C'+str(n).zfill(2) for n in range(1, 19)}
        if {f.criterion for f in grade.findings} != expected or len(grade.findings) != 18:
            raise ValueError('Incomplete rubric coverage')
        states = {f.status for f in grade.findings}
        if not states <= {'PASS', 'FAIL', 'INSUFFICIENT'}:
            raise ValueError('Unknown criterion result')
        if any(not f.evidence.strip() or not f.rationale.strip() for f in grade.findings):
            raise ValueError('Reviewer criterion lacks evidence or rationale')
        check_freeze(freeze)
        with core.db() as cx:
            if [r[0] for r in cx.execute('PRAGMA integrity_check')] != ['ok']:
                raise ValueError('SQLite integrity check failed')
        outcome['objective_gates'] = {'frozen_files_intact': True, 'fresh_process_equal': True,
            'complete_packet': True, 'distinct_reviewer_thread': True, 'sqlite_integrity_ok': True,
            'exact_criterion_set': True, 'native_boundary_checks_passed': True}
        outcome['outcome'] = ('M3_BLIND_PLANNING_FAILED' if 'FAIL' in states else
                              'M3_EVIDENCE_INSUFFICIENT' if 'INSUFFICIENT' in states else 'M3_BLIND_PLANNING_VALIDATED')
    except Exception as exc:
        outcome.update(error_type=type(exc).__name__, error=str(exc))
        trace = exc.__traceback__
        while trace:
            frame = trace.tb_frame
            if frame.f_code is ProductPlanningCore._prompt.__code__ and 'context exceeds' in str(exc).lower():
                prompt = frame.f_locals.get('prompt')
                outcome['context_refusal'] = {'phase': frame.f_locals.get('phase'),
                    'characters': len(prompt) if isinstance(prompt, str) else None,
                    'utf8_bytes': len(prompt.encode('utf-8')) if isinstance(prompt, str) else None}
            trace = trace.tb_next
        if outcome['executed']:
            blocked = (isinstance(exc, (CodexBlocked, EngineError, subprocess.TimeoutExpired))
                       or 'context exceeds' in str(exc).lower())
            outcome['outcome'] = 'M3_TRIAL_BLOCKED' if blocked else 'M3_EVIDENCE_INSUFFICIENT'
    finally:
        if backend:
            try:
                backend.close()
            except Exception as exc:
                outcome['close_error'] = str(exc)
                outcome['outcome'] = 'M3_EVIDENCE_INSUFFICIENT'
            outcome.update(transport_calls=backend.calls, usage_latest_total_per_thread=backend.usage,
                           role_threads={f'{p}/{r}': tid for (p, r), tid in backend.threads.items()})
        if core:
            try:
                export(core, root)
            except Exception as exc:
                outcome['export_error'] = str(exc)
                outcome['outcome'] = 'M3_EVIDENCE_INSUFFICIENT'
        outcome['duration_seconds'] = round(time.monotonic()-start, 3)
        outcome['at_utc'] = datetime.now(timezone.utc).isoformat()
        save(root / 'outcome.json', outcome)
        print(json.dumps(outcome), flush=True)
    return 0 if outcome['outcome'] == 'M3_BLIND_PLANNING_VALIDATED' else 1


if __name__ == '__main__':
    raise SystemExit(main())
