"""Fixed, local-only fresh-process reader; execute only after security review.

Arguments are an existing disposable temp directory and an opaque operation ID.
No external operation is attempted. This script writes JSON only to stdout.
"""
import json
import os
import socket
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch


def deny(*args, **kwargs):
    raise AssertionError('External effects are forbidden in the M2.8 probe')


def main():
    if len(sys.argv) != 3:
        raise ValueError('Expected disposable directory and operation identifier')
    # Fixed repository root, not a caller-supplied import/code path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    with ExitStack() as guard:
        for owner, name in ((socket, 'socket'), (socket, 'create_connection'),
                            (subprocess, 'Popen'), (subprocess, 'run'),
                            (os, 'system'), (os, 'popen')):
            guard.enter_context(patch.object(owner, name, deny))
        from evaluations.m2_8.parcelproof_local import LocalHistory
        store = LocalHistory(Path(sys.argv[1]))
        result = {'operation': store.get_operation(sys.argv[2]),
                  'repeat': store.evaluate_repeat(sys.argv[2])}
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
