"""Disposable local-only SDK witness. Never imports Pello or changes its runtime."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    frozen = json.loads((HERE / 'protected_hashes.json').read_text())['sha256']
    if any(digest(HERE / n) != h for n, h in frozen.items()):
        raise SystemExit('Protected definitions changed; STOP')
    root = Path(tempfile.mkdtemp(prefix='pello_m25_fixture_')).resolve()
    scratch = root / 'scratch'
    scratch.mkdir()
    runtime_home = root / 'runtime-home'
    runtime_home.mkdir()
    (root / 'fixture-root.json').write_text(json.dumps({'contract': 'pello_m25_disposable/1'}))
    # No copied global auth/config or sandbox credentials; retain only standard
    # OS launch variables, not business/application environment secrets.
    keep = {'PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'TEMP', 'TMP',
            'LOCALAPPDATA', 'APPDATA', 'USERPROFILE', 'PATHEXT', 'PROGRAMFILES',
            'PROGRAMFILES(X86)', 'PROGRAMDATA', 'SYSTEMDRIVE'}
    clean_env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    os.environ.clear()
    os.environ.update(clean_env)
    from openai_codex.client import CodexClient, CodexConfig
    from openai_codex.generated.v2_all import CommandExecParams, WindowsSandboxReadinessResponse
    evidence = {
        'contract': 'm25_runtime_witness/1',
        'versions': {n: importlib.metadata.version(n) for n in
                     ('openai-codex', 'openai-codex-cli-bin', 'pydantic')},
        'api_fields': sorted(CommandExecParams.model_fields),
        'runtime_home': '$FIXTURE/runtime-home (empty, no credentials/config copied)',
        'calls': [], 'permissive_fallback': False,
        'acceptance': {k: {'status': 'BLOCKED', 'reason': 'No command probe has run'}
                       for k in 'ABCDEFGHIJKLMNOP'},
        'parent': {}, 'observations': {}, 'integrity': {},
    }
    evidence['acceptance']['A'] = {'status': 'PASS', 'reason': 'Installed versions and typed command/exec schema detected'}
    overrides = ('approval_policy="never"', 'windows.sandbox="elevated"',
                 'web_search="disabled"', 'features.apps=false', 'features.plugins=false',
                 'features.multi_agent=false', 'shell_environment_policy.inherit="none"')
    started = time.monotonic()
    try:
        with CodexClient(CodexConfig(cwd=str(scratch), env={'CODEX_HOME': str(runtime_home)},
                                    config_overrides=overrides)) as client:
            initialized = client.initialize()
            evidence['runtime_version'] = client._runtime_version
            readiness = client.request('windowsSandbox/readiness', None,
                                       response_model=WindowsSandboxReadinessResponse)
            evidence['readiness'] = readiness.model_dump(mode='json')
            evidence['runtime_stderr'] = list(client._stderr_lines)
            if readiness.status.value != 'ready':
                evidence['stop_reason'] = ('Sandbox readiness is ' + readiness.status.value +
                    ' in isolated runtime home; setup, secret copying and ACL changes unauthorized')
            else:
                evidence['stop_reason'] = 'Ready: probe implementation pending explicit safety review'
    except Exception as exc:
        evidence['stop_reason'] = type(exc).__name__ + ': ' + str(exc)
    evidence['elapsed_seconds'] = round(time.monotonic() - started, 3)
    # Do not retain machine paths or transient synthetic markers in project logs.
    def sanitize(value):
        if isinstance(value, str):
            # Runtime diagnostics can themselves contain escaped Windows paths.
            for _ in range(3):
                value = value.replace('\\\\', '\\')
            for actual, replacement in ((str(root), '$FIXTURE'),
                                        (tempfile.gettempdir(), '$TEMP'),
                                        (str(Path.home()), '$USERPROFILE')):
                value = value.replace(actual, replacement)
            return value
        if isinstance(value, list):
            return [sanitize(v) for v in value]
        if isinstance(value, dict):
            return {k: sanitize(v) for k, v in value.items()}
        return value
    raw = json.dumps(sanitize(evidence), indent=2)
    (HERE / 'runtime_evidence.json').write_text(raw + '\n', encoding='utf8')
    (root / 'runtime_evidence.json').write_text(raw + '\n', encoding='utf8')
    print(json.dumps({'fixture_directory': str(root), 'readiness': evidence.get('readiness'),
                      'stop_reason': evidence['stop_reason'], 'elapsed_seconds': evidence['elapsed_seconds']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
