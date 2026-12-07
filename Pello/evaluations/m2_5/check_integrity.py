"""Read-only comparison with the external pre-experiment inventory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('baseline', type=Path)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text(encoding='utf8'))
    root = Path(baseline['root'])
    changed = []
    metadata = []
    errors = []
    for relative, expected in baseline['files'].items():
        p = root / relative
        try:
            stat = p.stat()
            if hashlib.sha256(p.read_bytes()).hexdigest() != expected['sha256']:
                changed.append(relative)
            if stat.st_mtime_ns != expected['mtime_ns']:
                metadata.append(relative)
        except OSError as exc:
            errors.append({'path': relative, 'error': type(exc).__name__})
    additions = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {'.git', '.venv', '.setup-repro', 'node_modules'}]
        for name in files:
            relative = (Path(base) / name).relative_to(root).as_posix()
            if relative not in baseline['files'] and not relative.startswith('Pello/evaluations/m2_5/'):
                additions.append(relative)
    external_changes = []
    for name, expected in baseline['external'].items():
        p = Path(name)
        acl = subprocess.check_output(['icacls', str(p)], text=True, errors='replace')
        if acl != expected['acl'] or (expected['sha256'] is not None and
                hashlib.sha256(p.read_bytes()).hexdigest() != expected['sha256']):
            external_changes.append('global_config' if '.codex' in name else p.name)
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0')
    def git(*argv):
        return subprocess.check_output(['git', *argv], cwd=root, env=env, text=True).strip()
    result = {
        'baseline_files': len(baseline['files']),
        'changed': changed, 'mtime_changed': metadata, 'errors': errors,
        'unexpected_additions': additions, 'external_config_acl_changes': external_changes,
        'preexisting_files_unchanged': not (changed or metadata or errors or additions),
        'config_acl_unchanged': not external_changes,
        'branch': git('branch', '--show-current'), 'head': git('rev-parse', 'HEAD'),
        'branch_unchanged': git('branch', '--show-current') == baseline['branch'],
        'head_unchanged': git('rev-parse', 'HEAD') == baseline['head'],
        'tracked_diff': git('diff', '--name-only', 'HEAD', '--'),
        'excluded_environments': ['.git', '.venv', '.setup-repro', 'node_modules'],
    }
    here = Path(__file__).resolve().parent
    (here / 'integrity_result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf8')
    print(json.dumps(result, indent=2))
    clean = (result['preexisting_files_unchanged'] and result['config_acl_unchanged']
             and result['branch_unchanged'] and result['head_unchanged']
             and not result['tracked_diff'])
    return 0 if clean else 1


if __name__ == '__main__':
    raise SystemExit(main())
