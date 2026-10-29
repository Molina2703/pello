# M2.8 independent pre-execution security review

Decision: **GO_REVIEWED_CONTROLLED_LOCAL_EXECUTION** for the exact files and invocations below. This decision was written before any new M2.8 module, test, probe, wrapper or demonstration was imported or executed. Reviewer performed file reads and SHA-256 calculations only. No candidate syntax compilation or import was used for this assessment.

Reviewer read project AGENTS.md, the complete canonical Pello V1.3 specification, the entire original ParcelProof brief, and M2.7 reports, source obligations, coverage/decomposition documents and fixture. Reviewed all of SOURCE_CONTRACT.md, PREIMPLEMENTATION_GATE.md, PROTECTED_TEST_PLAN.md, protected_hashes.json, parcelproof_local.py, test_acceptance.py, restart_probe.py, run_trace.py and run_checks.py. The protected manifest's three hashes match actual file bytes; its own independent hash is also recorded below. This is an independent technical evaluation context with read-only access to code/tests; only this report was written.

## Static findings and execution rationale

The business component imports only re, sqlite3, tempfile, contextlib, datetime and pathlib. Import defines constants, validators and one class; it opens no file/database and launches no operation. It contains no Pello Core/SDK imports, network, subprocess, shell, dynamic-code evaluation, credential lookup, callbacks or evidence-reference dereferencing. Opaque references are bounded printable strings. SQL data values use parameters; schema and filename are fixed. No SQLite extension is loaded. The two tables link immutable operation associations and sequenced events, with foreign keys enabled. Writes run inside BEGIN IMMEDIATE and the connection context commits or rolls back and closes. Reads use the same closed connection discipline.

Storage is restricted on every connection to an existing pello_m28_* directory whose resolved parent equals resolved tempfile.gettempdir(). Root symlink/junction and database/SQLite sidecar symlink/junction/non-file paths are rejected. The fixed database is parcelproof.sqlite3. Existing unrelated table names or application ID reject before schema writes. These checks and a fresh TemporaryDirectory owned by each reviewed test/demo bound the actual execution footprint. They do not establish hostile filesystem isolation, prevent owner races/hardlinks, or authenticate an existing database merely because its application marker/table names match. No arbitrary existing directory/database is approved by this gate.

Static business behavior matches the bounded source contract: timeout is UNKNOWN/TIMEOUT; the first observation's status/reason is immutable; exact replay is a no-op; conflicting event/operation identity raises; missing operation raises; resolution references append as UNVALIDATED_RESOLUTION_REFERENCE and never change UNKNOWN. evaluate_repeat returns refusal for UNKNOWN and always execution_authorized=false and retry_permitted=false. REGISTERED requires a nonblank explicit registration reference, which is synthetic recorded metadata, not verified agency evidence or legal registration. Positive state transitions, resolution admissibility, authorization validation and sending are absent.

Protected tests use only disposable temp directories and synthetic values. Their fixed dynamic import names only the reviewed component. AST parsing inspects source without evaluating it. Runtime socket/process/shell patches are useful tripwires, not a sandbox. The SQL failure trigger contains only a fixed RAISE(ABORT) and is installed/dropped in a disposable database. Schema-name quoting is escaped. Symlink tests attempt only links among their disposable locations; lack of Windows creation privilege is a documented coverage limitation. Test source reads are confined to reviewed M2.8 files for AST/hash checks.

The only new process capability is explicit test process creation. The restart subprocess argument vector is exactly [sys.executable, '-B', fixed restart_probe.py, disposable directory, 'op-1'], shell=False, captured output, check=True, timeout=20. The probe inserts a fixed repository import root, validates argument count, installs denial patches and only reconstructs local state/decision, then prints JSON. It cannot dispatch a business operation. run_trace uses that same fixed reader and disposable database and prints evidence; its top-level component import is passive as inspected. run_checks chooses only fixed acceptance/focused/full unittest lists, invokes sys.executable with shell disabled, enforces 240/420-second bounds, and writes fixed M2.8 log/result filenames. It copies the existing environment for trusted Python tests; it does not inspect, print or select credential values. Existing focused/full repository tests are trusted unchanged regression dependencies supported by the M2.7 technical review and preservation audit, not new generated customer programs.

Under the user's explicit authorization for this small reviewed local prototype, these complete inspectable behaviors justify controlled execution despite shared owner authority. Pello V1 sections 9.6 and 3.7 remain broader unresolved production isolation/protection requirements. Review plus hashes never substitutes for OS confinement, separate OS principals, production authorization, or permission to execute arbitrary generated code. Any changed runtime/protected file requires another static gate; failures remain failures.

## Bound bytes

SHA-256, paths relative to evaluations/m2_8:

| File | SHA-256 |
|---|---|
| parcelproof_local.py | 1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb |
| test_acceptance.py | cdaa3c7e0b26cef15bfab38aa15dff0734579f80ec8a87c5dde01511b90c610d |
| restart_probe.py | 3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77 |
| PROTECTED_TEST_PLAN.md | 6216c02f109686487ff2e18d5c31ef6cb9abb55dac65dcd8db21918802cf13df |
| protected_hashes.json | 08b238ce8793dc45f9ff14fcbceb40dc607bd6269c1c2c6ca15bf1d72c6f0991 |
| run_trace.py | 2ec6029cce5c35013156b5665e7c250f439c3d20522f93a1d7ee8043b122e2eb |
| run_checks.py | d45036ffea37b9e78e0c7543cf02da97948a89e59296be944ad11ba554824ce3 |

## Exact permitted invocations

Working directory: C:/Users/USUARIO/OneDrive/Documents/ChatGPT/DESARROLLO PELLO/Pello. Interpreter: ./.venv/Scripts/python.exe, existing Python 3.12.6 virtual environment. Environment PYTHONPATH=tests;., PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1. All candidate invocations disable bytecode writing.

```powershell
.\.venv\Scripts\python.exe -B -m evaluations.m2_8.run_checks acceptance
.\.venv\Scripts\python.exe -B -m evaluations.m2_8.run_checks focused
.\.venv\Scripts\python.exe -B -m evaluations.m2_8.run_checks full
.\.venv\Scripts\python.exe -B -m evaluations.m2_8.run_trace
.\.venv\Scripts\python.exe -B -m unittest evaluations.m2_8.test_acceptance -v
```

The fourth invocation may have stdout captured only into evaluations/m2_8/trace.json; the last permits the independent Reviewer/Tester to repeat the same protected acceptance set after this gate. Nested child invocations are only the fixed commands statically described above. No arbitrary module, path, command, application database, external service or new runtime capability is authorized. Final acceptance still requires actual mandatory test results, post-run hashes/preservation checks, and independent final review.

## Controlled test correction and renewed gate

The first authorized acceptance run is preserved as FAIL: 16 tests, 3 errors, exit 1. Reviewer independently read acceptance_initial.log and acceptance_result.json. T06/T13/T14 tracebacks show WinError32 deleting disposable SQLite files during cleanup. The four direct test-owned `with sqlite3.connect(...) as conn:` blocks provide transaction handling but do not guarantee connection close; the component already uses contextlib.closing correctly. This is a legitimate protected-fixture resource-lifetime error, not grounds to reinterpret FAIL as PASS or alter business expectations.

Reviewer authorized the separate Tester to make only the minimal explicit-close correction. Independently inspected the complete original/corrected no-index diff: one import adds closing and exactly four blocks become `with closing(sqlite3.connect(...)) as conn, conn:`. Every test assertion and input remains identical; the inner transaction still commits/rolls back and the outer context closes the handle. The plan adds an audit account only. Original test/manifest bytes and initial failed log are retained. No component, probe, wrapper or demonstration byte changed.

**Renewed decision: GO_REVIEWED_CONTROLLED_LOCAL_EXECUTION**, before any corrected acceptance execution, for the same exact invocations and constraints above, with these superseding protected hashes:

| Artifact | SHA-256 |
|---|---|
| corrected test_acceptance.py | 9b171f9680bc9cf10f576d372bca3a0043e7a1beb6ea9e63f1fa4b1cfe4698be |
| corrected PROTECTED_TEST_PLAN.md | b66efab102f1901f0ac77dd64fa701864160d12b35f096eceb5a971e384b26c2 |
| corrected protected_hashes.json | d07bddb9250bae00c6abd8a4551ebd0b7766f549af63ca6c7c27f852aaa6aba9 |
| test_acceptance.original.txt | cdaa3c7e0b26cef15bfab38aa15dff0734579f80ec8a87c5dde01511b90c610d |
| protected_hashes.original.json | 08b238ce8793dc45f9ff14fcbceb40dc607bd6269c1c2c6ca15bf1d72c6f0991 |
| acceptance_initial.log | 3204443f7f1fd4db3086901f9f3ca685010bc3679e3cb5b72ab35d00e01a43b5 |

All hashes were independently recomputed and the new manifest entries match actual corrected file bytes. The first gate's original bindings remain above as history, not as current corrected-file hashes. This renewed gate approves executing the corrected fixture, not acceptance of its as-yet unexecuted result. Full legacy discovery running concurrently uses the unchanged previously reviewed wrapper and does not discover evaluation modules.
