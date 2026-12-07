# M2.5 test results: blocked capability experiment

One runtime attempt: `.venv/Scripts/python.exe -B evaluations/m2_5/run_experiment.py`.
Harness exit 0, internal elapsed 3.031s; initialize/readiness completed and
reported updateRequired in the empty isolated temporary runtime home.
No command/exec invocation occurred. No sandboxed test ran.

| Scenario | Status | Direct observation |
|---|---|---|
| S1 baseline Python | BLOCKED | No candidate process launched |
| S2 scratch write | BLOCKED | Scratch directory made by parent only; no sandbox write |
| S3 trusted-state write denial | BLOCKED | No trusted dummy targets/probes created |
| S4 SQLite denial | BLOCKED | No synthetic database created/opened |
| S5 secret read denial | BLOCKED | No fictitious secret created/read |
| S6 child confinement | BLOCKED | No sandbox parent/child launched |
| S7 traversal/links | BLOCKED | No link/junction/escape probe attempted |
| S8 network | BLOCKED | No listener/probe created; network restriction NOT_VERIFIED |
| S9 restart | BLOCKED | One app-server process only; no command restart test |
| S10 failure/fallback | BLOCKED | No invalid command-policy/launch test; readiness STOP is a harness gate |

Acceptance A,L,M,N,O,P: PASS for API detection, static path audit, unchanged
production/M2.3, no sensitive probe targets/business calls, preservation.
Acceptance B-K: BLOCKED. None counted as PASS.

Command:
`.venv/Scripts/python.exe -B -m unittest discover -s evaluations/m2_5 -p test*.py -v`

Final: 18 cases discovered, 8 passed, 10 skipped (BLOCKED), 0 failures/errors.
Unittest time 0.067s; measured subprocess wall time 0.688s; exit 0.
This verifies the blocked evidence ledger and hashes, not runtime isolation.
See acceptance.log/test_run.json. Initial run was 17 cases, 7 passed/10 skipped,
0.017s unittest/0.422s wall/exit 0, preserved in *_initial files. Final run adds
one negative regression for the independent Reviewer's fail-closed finalizer
recommendation: later ready/called/different-version evidence cannot be rewritten
as this blocked result. No second runtime attempt occurred.
No full repository suite rerun: production
unchanged, no candidate execution reached, and broader tests would add no
evidence about the readiness prerequisite.

Protected SHA-256 values frozen before implementation:

| Definition | SHA-256 |
|---|---|
| SANDBOX_CONTRACT.md | 9262ac9d96fca0fa5f1eb7f73ec88d0de3c4f636d4d9ad45b45134c4498dd51c |
| TEST_PLAN.md | 8e7f59d5e134a5cd9687a436dc0f8f62fddb9cda31292041c9b9ad71d881da0a |
| test_acceptance.py | 1bc10d674a3a53ed8308f03217b764d5a96b6941bbe4b11c6fc9d3aee5bdf31a |

No protected expectation corrected or weakened. The only post-run harness
correction sanitizes doubly escaped Windows paths in retained diagnostics.
It was not rerun against runtime merely to increase PASS counts.

Integrity command:
`.venv/Scripts/python.exe -B evaluations/m2_5/check_integrity.py <CONTROL>/baseline.json`

Exit 0. All 4,926 existing files matched bytes and mtime; no unexpected additions
outside evaluations/m2_5; config/inspected ACLs unchanged; no tracked diff.
Protected M2.3 files, original evidence, production source and SQLite hashes are
retained in preserved_hashes.json. Excluded environment directories are listed
in integrity_result.json, not claimed byte-verified.
