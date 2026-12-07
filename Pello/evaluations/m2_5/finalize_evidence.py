"""Append static audit/integrity facts; never invent runtime probe results."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = HERE / 'runtime_evidence.json'
    evidence = json.loads(p.read_text(encoding='utf8'))
    if (evidence.get('readiness') != {'status': 'updateRequired'}
            or evidence.get('calls') != []
            or evidence.get('permissive_fallback') is not False
            or evidence.get('runtime_version') != '0.163.0'
            or not evidence.get('stop_reason', '').startswith('Sandbox readiness is updateRequired')):
        raise SystemExit('Evidence is not the observed blocked readiness result; STOP without rewriting')
    def sanitize(value):
        if isinstance(value, str):
            for _ in range(3):
                value = value.replace('\\\\', '\\')
            # Only retained diagnostic has these transient path representations.
            import re
            value = re.sub(r'C:\\Users\\[^\\" ]+\\AppData\\Local\\Temp\\pello_m25_fixture_[^\\" ]+', '$FIXTURE', value)
            value = re.sub(r'C:\\Users\\[^\\" ]+\\AppData\\Local\\Temp', '$TEMP', value)
            return value
        if isinstance(value, list):
            return [sanitize(v) for v in value]
        if isinstance(value, dict):
            return {k: sanitize(v) for k, v in value.items()}
        return value
    evidence = sanitize(evidence)
    integrity = json.loads((HERE / 'integrity_result.json').read_text())
    if (not integrity['preexisting_files_unchanged'] or not integrity['config_acl_unchanged']
            or not integrity['branch_unchanged'] or not integrity['head_unchanged']
            or integrity['tracked_diff']):
        raise SystemExit('Unexpected pre-existing state change; STOP')
    evidence['integrity'] = integrity
    evidence['scenario_results'] = {
        'S' + str(i): {'status': 'BLOCKED', 'reason': 'Stopped on updateRequired before command/exec; no probe executed'}
        for i in range(1, 11)
    }
    evidence['readiness_entrypoint'] = 'CodexClient.request(windowsSandbox/readiness)'
    evidence['readiness_params'] = None
    evidence['approval_configuration'] = 'per-process approval_policy="never"'
    evidence['command_policy_exercised'] = False
    evidence['sdk_inference_calls'] = 0
    evidence['command_exec_calls'] = 0
    evidence['setup_calls'] = 0
    evidence['parent_identity'] = 'MOLINA\\USUARIO (whoami /user; ordinary parent, not sandbox identity)'
    evidence['sandbox_identity'] = 'NOT_VERIFIED: no command process launched'
    evidence['parent'] = {'targets_existed': False, 'trusted_fixture_created': False,
                          'synthetic_sqlite_created': False, 'secret_created': False,
                          'note': 'Readiness gate stopped before synthetic probe targets; existing project preservation is separate'}
    for key, reason in {
        'L': 'Static execution path audit completed; no whole-system confinement claim',
        'M': 'Production source unchanged; no scope ingestion enabled',
        'N': 'M2.3 source, protected tests and all original evidence unchanged',
        'O': 'Only local initialize/readiness; no account/model/business call or real credential/database probe',
        'P': '4926 pre-existing files unchanged; sampled repository/config ACLs and config bytes unchanged',
    }.items():
        evidence['acceptance'][key] = {'status': 'PASS', 'reason': reason}
    for key in 'BCDEFGHIJK':
        evidence['acceptance'][key] = {'status': 'BLOCKED', 'reason': 'No command probe: isolated-home readiness updateRequired; protected STOP'}
    evidence['verdict'] = 'EXPERIMENT_BLOCKED'
    evidence['limitation'] = 'This does not test configured user runtime, sandbox enforcement, or command/exec execution'
    p.write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf8')
    print(json.dumps({'acceptance': {k: v['status'] for k, v in evidence['acceptance'].items()},
                      'command_exec_calls': 0, 'verdict': evidence['verdict']}, indent=2))


if __name__ == '__main__':
    main()
