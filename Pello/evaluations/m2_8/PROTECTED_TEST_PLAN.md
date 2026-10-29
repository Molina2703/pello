# M2.8 protected independent test plan

Prepared by the separate Tester before candidate implementation. Read sources:
`AGENTS.md`, all of `PELLO_V1_PRODUCT_SPEC.md` v1.3, and the original
`evidence/phase3c3/heldout-i-spec.md`. No new module, test, or probe was executed
while preparing this set. Execution is gated on the separate security review.

## Bounded contract

Only `evaluations.m2_8.parcelproof_local.LocalHistory` is exercised. The existing
disposable direct child of `tempfile.gettempdir()` must be named `pello_m28_*`;
the only persistent file is `parcelproof.sqlite3`. Reject symlinks, other paths,
unrelated existing schemas and malformed inputs. Operation/event IDs match
`[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}`; package, authorization and evidence references
are nonblank printable text of at most 200 characters (including opaque path-like
text which must never be dereferenced). Aware ISO timestamps are retained verbatim.
Identifier syntax and bounds, timestamps, SQLite and this filename are reversible technical choices,
not customer or cadastral policy. Opaque evidence references are synthetic
metadata, never filesystem paths or proof of independent authority.

The exact API is the Planner-provided `record_operation`, `record_outcome`,
`record_timeout`, `record_resolution_reference`, `get_operation`,
`evaluate_repeat`. New writes return True, exact replay False, conflicting replay
ValueError; event IDs are global. First observation is immutable, including its
reason. Further same-status observation events may append; different statuses or
TIMEOUT/OBSERVATION substitutions fail. No outcome resolution mechanism exists.
An unvalidated documentary reference cannot clear UNKNOWN, authorize a retry,
or authorize execution. Evaluation of a missing operation raises ValueError.

## Fixed T01–T16 coverage

| Test | Required evidence |
| --- | --- |
| T01 | New operation and exact package/authorization/time association; no invented initial outcome. |
| T02 | Timeout recorded as UNKNOWN/TIMEOUT with evidence and associations. |
| T03 | Reopened store has identical UNKNOWN history. |
| T04 | Fixed fresh Python process reads identical persisted state. |
| T05 | Missing documented resolution refuses; nonexistent operation fails closed. |
| T06 | Repeated evaluation does not mutate, retry, or add records. |
| T07 | Opaque identifiers preserved; documentary note explicitly unvalidated. |
| T08 | Operation/event exact replay is no-op; conflicts and cross-operation event ID reuse reject atomically. |
| T09 | Contradictory first observations reject; same status can append; UNKNOWN cannot promote. |
| T10 | Invalid IDs/statuses/timestamps/references and orphan events reject without state corruption. |
| T11 | Refusal survives both reopening and fresh process. |
| T12 | No positive authority before outcome or after documentary references; UNKNOWN barrier remains. |
| T13 | Runtime network/shell denial; fixed temp storage boundary and unrelated database rejection. |
| T14 | Independent SQL integrity checks and deterministic AFTER INSERT abort verify transaction rollback and subsequent recovery. |
| T15 | No trusted Pello imports, third-party imports, network/process/dynamic code APIs, or symlink storage escape. |
| T16 | Source statuses preserved, REGISTERED requires explicit registration reference, no authorization inferred; protected file hashes unchanged. |

T14 discovers the single event history table by its `event_id` column, then
creates/drops a deliberately aborting trigger only in the disposable SQLite DB.
This is independent failure injection, not application failure simulation.
Symlink assertions run when Windows privileges allow creation; privilege absence
does not prove symlink protection and remains a limitation for security review.

## Isolation and limits

Every candidate import and API call occurs under socket/process/shell denial
patches. These are regression tripwires, not an operating system sandbox. Static
AST inspection and separate pre-execution security review are also required.
The only subprocess is `[sys.executable, '-B', fixed_restart_probe_path,
disposable_directory, 'op-1']` with `shell=False`, bounded timeout, and captured
JSON. The reviewed probe only reads via the same local API and denies network,
shell and subprocess APIs. No n8n, MCP, credentials, production data, trusted
Pello runtime, SDK engine, workflow, email, or external submission is used.

Candidate syntax and protected-file integrity may be inspected without execution.
After the separate security gate, root may execute with bytecode writing disabled
using the approved Python interpreter from the repository root:
`python -B -m unittest evaluations.m2_8.test_acceptance -v`.

The hashes cover this plan, the test module and the fixed probe. The manifest
cannot hash itself; root must independently retain its SHA-256 and verify all
four protected files before/after Coder and after execution. Coder may read but
must not write any protected file. If a legitimate test correction is necessary,
Tester must document why and establish a new freeze before reattempting.

This set proves only a local, bounded history/refusal prototype. It cannot prove
live submission, independent document authenticity, legal registration, complete
ParcelProof delivery, real recovery policy, or completion of Pello V1.

## Controlled Tester correction after first acceptance

The first authorized acceptance run remains FAIL: T06, T13 and T14 encountered
Windows `PermissionError` / `WinError32` during disposable-directory cleanup.
The independent Reviewer inspected the raw failed log and confirmed that four
direct SQLite contexts in the protected test module used SQLite's transaction
context without guaranteed connection closure. This is a test resource-lifetime
defect; candidate connections already close explicitly. Assertions are unchanged.

Root and the independent Reviewer authorized the separate Tester to import
`contextlib.closing` and replace exactly those four contexts with
`with closing(sqlite3.connect(...)) as conn, conn:`. The inner transaction
context retains commit/rollback behavior; the outer context guarantees close.
No candidate code or expected behavior changed. The fixed probe is unchanged.
The corrected test and probe have not been executed at this new freeze;
independent static security re-review is required before rerunning them.

Original protected files are preserved as `test_acceptance.original.txt` and
`protected_hashes.original.json`; root preserves the first raw acceptance log.
Original SHA-256 values retained for comparison:

| Original artifact | SHA-256 |
| --- | --- |
| test_acceptance.py | cdaa3c7e0b26cef15bfab38aa15dff0734579f80ec8a87c5dde01511b90c610d |
| restart_probe.py | 3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77 |
| PROTECTED_TEST_PLAN.md | 6216c02f109686487ff2e18d5c31ef6cb9abb55dac65dcd8db21918802cf13df |
| protected_hashes.json | 08b238ce8793dc45f9ff14fcbceb40dc607bd6269c1c2c6ca15bf1d72c6f0991 |

`protected_hashes.json` records the new test/plan hashes after this authorized
correction. Root must retain the new manifest hash independently, verify both
original backups, and compare protected bytes before and after the next run.
