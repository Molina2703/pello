# M2.9 independent security review

Current decision: **GO_REVIEWED_CONTROLLED_CORE_EXECUTION** for the exact frozen files, invocations and conditions in the final static gate below. Initial design decision was pending; no candidate execution occurred before this gate.

This separate Reviewer context read AGENTS.md, all 1,217 lines of canonical Pello V1.3, the full original ParcelProof brief, M2.8 security/source/technical review, protected plan, exact component, corrected protected tests, fixed restart probe and recorded hashes. It independently read the existing pipeline.py, pipeline_store.py, ai_supervisor.py, verification_worker.py, supervised.py, bridge.py, pipeline_contracts.py, model_policy.py and relevant Supervisor storage/hash implementation. All activity so far is source reads, metadata and SHA-256 calculation; no candidate import, compilation or execution occurred. Reviewer writes only this security review and REVIEWER_REPORT.md during this design stage.

## Architecture decision

The proposed evaluation-only adapter can exercise actual Core if it instantiates the existing IncrementalPipeline and calls create_pipeline/run_pipeline unchanged. Core must own reservation, plan persistence, observed component changes, verification_worker launch/results, review correlation, immutable-suite/source checks and Git checkpoint. A deterministic plan and hash-pinned copier replace backend model behavior only. This is actual Core execution with a fixture backend, not autonomous planning/coding, actual SDK invocation, production integration or arbitrary generated-code execution. Core's existing **TESTED WITH MOCKS** classification must remain intact.

A separately authorized, single fixed-artifact verification job is legitimate only if its specification explicitly states this bounded purpose. It must not promote the original isolated_offline_scope manifest, strip its execution guard, satisfy/erase C13 dependencies, or imply live ParcelProof submission authority. Original ParcelProof requirements and P-7/live-agency/positive recovery blockers remain unchanged. A successful local job does not complete V1-01/02/04/13/19 or the customer product.

The original M2.8 test is 21,834 bytes. Copying it into Core workspace would violate the existing 20,000-byte review guard; overriding that guard or splitting/spoofing original tests is unacceptable. Its actual __file__ and fixed probe imports require a real evaluations/m2_8 directory hierarchy. A protected wrapper may load the unchanged original test class from a nested protected suite and assert the parent process imported the workspace component. The child probe may execute a protected duplicate of the exact same component only if independently pinned equal to delivered bytes and explicitly reported as such. No __file__ spoofing, weakened test, changed original test/probe/plan/manifest, or repository fallback is acceptable. The protected root wrapper must keep discovery count exact, and child bytecode writes must be disabled so materialized_integrity remains meaningful.

An explicit one-shot external Reviewer handoff may leave Core's genuine reviewer operation IN_FLIGHT and attempt VERIFIED, with no result initially. A fresh independent decision can then be written as the exact persisted response and consumed by normal _turn recovery on resume, followed by normal _finish_review/checkpoint. It must never insert approvals or modify state in SQLite directly. This is a controlled handoff using existing result recovery, not evidence of arbitrary crash recovery or authenticated SDK review. A missing-response negative test must use its own project and retain the real BLOCKED result; resetting that stage to force continuation is prohibited.

## Pending gate

First wrapper inspection found a blocking test-harness defect: importing ParcelProofLocalAcceptance preserves its original __module__, so unittest module fixtures are selected from the original M2.8 test module. The wrapper's own setUpModule/tearDownModule are not executed for that class. Consequently its proposed import-provenance and post-execution hash assertions would not establish the claimed checks. Parent and separate Tester were informed before execution. The wrapper must receive a controlled Tester correction and freeze; exact corrected source must be reviewed again. Original M2.8 assertions remain unchanged.

Before any candidate execution, inspect all adapter/harness/wrapper/test source, manifest, protected freeze and exact invocation; record hashes and permitted effect footprint. Require fixed allowlisted paths and exact source hashes before copying, a fresh evaluation state root, no default SDK backend/probe, no network/secrets/external service, no shell or arbitrary module/command dispatch, bounded processes, immutable preexisting material and independently authored Reviewer evidence only after real mandatory test evidence exists. No final acceptance is granted by this design assessment.

Hashes independently recomputed at design inspection:

| File | SHA-256 |
|---|---|
| athis_autopilot/pipeline.py | 04cfafcd0561946c5fe08f6935d92f31480a575a927e2c213f7a47c6cb1521b1 |
| athis_autopilot/pipeline_store.py | 6be6ba1ffaabd4cab25102ca7d7a785f5e87d0c67384bd088b2403c82f15b03f |
| athis_autopilot/ai_supervisor.py | 5564cae7876f6361a51d81bd9083523105857b88c770f2b6393b2a59647ae811 |
| athis_autopilot/verification_worker.py | 2baeabdce428f1e158b597ac154dc34ceb58215a5f4113a88f56705519cdae1a |
| evaluations/m2_8/parcelproof_local.py | 1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb |
| evaluations/m2_8/test_acceptance.py | 9b171f9680bc9cf10f576d372bca3a0043e7a1beb6ea9e63f1fa4b1cfe4698be |
| evaluations/m2_8/restart_probe.py | 3a2d5aa62c6473e8be5fe987e8409ae5085ffea3f21c8ffb5e8e7d9579915f77 |
| evaluations/m2_8/PROTECTED_TEST_PLAN.md | b66efab102f1901f0ac77dd64fa701864160d12b35f096eceb5a971e384b26c2 |
| evaluations/m2_8/protected_hashes.json | d07bddb9250bae00c6abd8a4551ebd0b7766f549af63ca6c7c27f852aaa6aba9 |

Shared owner authority, procedural role separation, hashes, runtime patches and source review are not OS isolation, separate-principal access control, production authorization, or evidence authenticity against a hostile owner. Pello V1 sections 3.7, 3.8, 9.6 and 9.7 remain broader target requirements.

## Final static pre-execution gate

Reviewer independently inspected all of integration.py, run_demo.py, run_checks.py, corrected test_m28_delivery.py, test_acceptance.py, negative_fixture.txt, PROTECTED_TEST_PLAN.md and protected_hashes.json, and the integration contract/execution map. No new candidate was imported, compiled or executed. Independently recomputed frozen hashes agree with Tester's manifest and independently retained manifest digest. The wrapper defect described above was corrected by the separate Tester before freeze, not after a failure: GuardedDeliverySuite.run now validates genuine protected-test provenance before super().run, and uses finally to check workspace component provenance and all original bytes afterwards. load_tests supplies the unchanged original class exactly once. Static Python 3.12 unittest suite implementation confirms this guard surrounds the actual suite; the original class's module is never spoofed.

The adapter imports existing Core but never instantiates SDKBackend, probes an account, invokes an SDK worker, generates business code, dispatches an arbitrary path/command, dereferences opaque references or grants execution authority. Its capabilities and thread/turn identifiers are explicitly synthetic fixture data, including authenticated=true solely for existing routing schema. This is not evidence of account authentication or model availability. FixedBackend.prepare stores role-specific local identifiers; Core owns actual operation reservation/session rows. Only fixed Planner data and the exact pinned component/receipt are returned. The backend cannot manufacture a review verdict: its reviewer branch saves actual objective context then deliberately raises the named SystemExit. Normal _turn recovery consumes the independently authored result on a later normal run_pipeline invocation. No Core method, guard, verification result, SQLite stage, approval, exchange or checkpoint is replaced.

setup is approved only when its reviewed caller has just created a fresh direct system-temp child named pello_m29_*. It creates input fixtures and runtime/ there. The prefix/path checks are procedural safeguards; arbitrary existing matching directories, hostile descendants, owner races and hardlinks are outside this approval. All business SQLite files remain separate fresh pello_m28_* temporary directories created by unchanged original tests. reconstruct opens only this disposable Core database with mode=ro and reads fixed table/order names; it performs no migration or stage transition. Parent and fixed fresh-process reconstruction must compare equal with unchanged database bytes.

The fixed added Git configuration invocation is ['git','config','core.autocrlf','false'] in the newly created disposable Core delivery workspace only, shell=False, timeout=10. It preserves reviewed component bytes in the eventual Git blob. No global configuration, primary repository source or historical evaluation is changed. Existing trusted Core runs fixed Git init/add/commit/diff/inspect and launches its actual Python -I verification_worker, environment-filtered to PATH/SYSTEMROOT/WINDIR/COMSPEC/TEMP/TMP. Core enforces its existing 30-second worker bound and may run fixed taskkill on the worker PID to stop its process tree. The original probe uses fixed Python -B, shell=False, timeout=20, and reads only local synthetic state. Wrapper imports validate exact hashes before any component execution. Parent executes the clean-workspace artifact; child probe executes the exact-hash protected duplicate, an explicit limit of this evidence.

run_demo prepare creates one fresh retained container and stops at genuine VERIFIED/IN_FLIGHT/no-result/no-checkpoint state. resume validates that fixed root, calls real run_pipeline, exports real native records and tests.json/tests.log, checks fixed fresh-process reconstruction (30 seconds), and creates a local delivery.bundle with fixed git bundle arguments (30 seconds). It never authors its own Reviewer response. The result must not be resumed until this independent Reviewer has inspected actual evidence and issued a correlated decision. Missing evidence remains failure/blocking. Intermediate flow states and successful worker exit 0 are explicitly labelled source/predicate inferences because existing Core does not persist those literal chronological events or raw exit integer. This honest inference is acceptable for this bounded evaluation; native counts/logs and outer process exits remain actual evidence.

run_checks selects only three fixed reviewed unittest target lists, invokes existing Python with shell=False and timeout=480, captures exit/log/duration and writes only fixed M2.9 evidence files. Acceptance may run only after the real completed demonstration so its final mandatory case is not omitted. Focused/full tests are unchanged trusted repository dependencies, also executed as the prior reviewed regressions; their existing behavior is not new generated customer code. The wrapper inherits environment for trusted tests but does not read, print or select credential values. The acceptance negative cases intentionally mutate only disposable test copies, append only inert text to disposable source after execution, or add one fixed self.fail test. They preserve actual FAILED/BLOCKED results without execution of changed source, Reviewer calls on failure, approval reset or checkpoint.

### Frozen gate bindings

All paths below are relative to evaluations/m2_9; these current digests supersede preliminary in-progress runtime inspections.

| File | SHA-256 |
|---|---|
| integration.py | 461f458f8745bae41f7396bb4c2d5f5dec3df84df59ced945f51d006149315c8 |
| run_demo.py | 3eb688e2d9cc2be5cac0cf35f0098782014e65069a969c61c545f05161aa672b |
| run_checks.py | 8d2770c78331404dcb758f2a98498cfa54b5c1b1e8a31f23ec358247d5b9eb55 |
| test_acceptance.py | 8aaa4df406eddac2ee4a5a2bae353660e027b3fb2d39f5307e23fff15fef266d |
| test_m28_delivery.py | 780f76a874a0095e5d1c4096f5fe1f422f9cd88c9c2404de62c43f48d2e453cf |
| negative_fixture.txt | f3d954ddfaeb4c1c527255350eb8c92237b23767247f9162eadb0df96d402ff9 |
| PROTECTED_TEST_PLAN.md | 4e509445decc49de748bf7a7f080ae8edecf9fd97597ad70c696406e28796a05 |
| protected_hashes.json | 3d3f9d8cfab42ba8cf8c66ded4d8d317a18dbd382a36dec62dd156bd80d84098 |

### Exact approved invocations

Working directory: C:/Users/USUARIO/OneDrive/Documents/ChatGPT/DESARROLLO PELLO/Pello. Interpreter: existing ./.venv/Scripts/python.exe, Python 3.12.6. Environment PYTHONPATH=tests;., PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1. No -O or arbitrary startup code is allowed. Commands:

```powershell
.\.venv\Scripts\python.exe -B -m evaluations.m2_9.run_demo prepare
.\.venv\Scripts\python.exe -B -m evaluations.m2_9.run_demo resume
.\.venv\Scripts\python.exe -B -m evaluations.m2_9.run_checks acceptance
.\.venv\Scripts\python.exe -B -m evaluations.m2_9.run_checks focused
.\.venv\Scripts\python.exe -B -m evaluations.m2_9.run_checks full
.\.venv\Scripts\python.exe -B -m unittest evaluations.m2_9.test_acceptance -v
```

Nested subprocesses are exactly the fixed reviewed commands described above, including original M2.8 tests/probe, trusted Core Git/verifier and fixed read-only reconstruction. Capture outer command output only in M2.9. Each run_checks mode is initially approved once; preserve failed/incomplete logs/results under distinct names before any repeat, and retain all failed disposable roots needed to diagnose a demonstration failure. Do not overwrite prior evidence. Any runtime/protected byte change requires a fresh static gate before execution. No historical evidence-writing wrapper is approved. No production change, external connection, secret access, real cadastral submission, deployment, OS ACL/SDK policy change, arbitrary generated code or new pipeline is authorized by this decision. Final technical acceptance still requires real results, preservation checks and independent final review.

## First real preparation failure and renewed static gate

The first approved prepare invocation is **FAIL, exit 1**, retained in prepare_initial.log/result/core.json and the untouched disposable pello_m29_p1zjkd0p root. Independently read its native pipeline-report.json and git status/diff: project BLOCKED, integrity=false, no task, attempt, operation, exchange, session or checkpoint; .gitignore and PRODUCT.md differ from initial commit. The initial local core.autocrlf=false setting after Core's initial commit exposed CRLF/LF baseline differences. Existing initial-workspace guard correctly refused planning. The driver then indexed the empty attempt list and raised IndexError. No business tests or candidate execution occurred; neither failure is relabelled PASS.

Reviewed the narrow fixture correction before rerun. After setting local autocrlf=false, setup loops over exactly PRODUCT.md and .gitignore, runs ['git','show','HEAD:'+name] in the fresh disposable workspace with shell=False, check=True, capture_output=True, timeout=10 and restores those two generated initial files to their actual committed bytes. This changes no HEAD, Core source, test, specification meaning, SQLite state or guard; it satisfies the genuine initial commit baseline before planning. The original artifact does not exist in workspace yet. The driver now checks for an empty attempt list before indexing, so an actual Core failure retains its blocker diagnosis. No protected acceptance byte changed. The failed project remains BLOCKED and is never reset/reused; only a new fresh preparation is approved.

**Renewed decision: GO_REVIEWED_CONTROLLED_CORE_EXECUTION** for the same exact commands, with superseding runtime hashes:

| File | SHA-256 |
|---|---|
| integration.py | 31d3e22632a3b604b29503fb3036d5d311eeaf37b8d68defab7240f6e2f18465 |
| run_demo.py | a05e8af629803b2fdc01297ce24949f75607f294ce68a93ce2a5df81c7ccce55 |
| run_checks.py unchanged | 8d2770c78331404dcb758f2a98498cfa54b5c1b1e8a31f23ec358247d5b9eb55 |
| protected_hashes.json unchanged | 3d3f9d8cfab42ba8cf8c66ded4d8d317a18dbd382a36dec62dd156bd80d84098 |
| prepare_initial.log | d1d57568ba26a8f0a1762c34980916952da99164fdc429f222d7d3a1eb30d210 |
| prepare_initial_result.json | a63126ec19bbdbf0b861b96efa8e875b7b73200971a06d60073d4225c81fc490 |
| prepare_initial_core.json | 3d598741fa72b56e626198af3befed009af9c46e05356ca582f324781f12d5f9 |

Prior runtime bindings remain audit history, not approval of mismatched bytes. This renewed gate precedes corrected execution and grants no unobserved success or Reviewer approval.

## Second real preparation failure and consistent initial Git policy

The second approved prepare invocation also remains **FAIL, exit 1**, retained in prepare_second.log/result/core.json and untouched pello_m29_bw21fbg0. Independently read the native blocked report: again no tasks/attempts/operations/exchanges/sessions/checkpoints or business tests. Independent git status still shows the two initial generated files modified, even though git ls-files --eol reports index/worktree LF and git diff --numstat is empty. This supports a Git conversion/index-policy mismatch; the exact internal Git mechanism is not claimed proven. The existing guard remains authoritative and is not changed or bypassed. The improved driver now reports the real blocker correctly.

Reviewed the replacement fixture policy in full before third execution. The previous Git-show restoration loop is removed. _initial_git_policy saves only GIT_CONFIG_COUNT, GIT_CONFIG_KEY_0 and GIT_CONFIG_VALUE_0; sets exactly 1/core.autocrlf/false; and restores each original value or absence in finally, without printing values. Only the actual create_pipeline call is wrapped. The native initial Git commit and later native artifact checkpoint therefore begin under the same byte-preserving policy. After creation, the existing fixed repository-local Git config command persists that identical policy. No environment overlay extends into business verification; no global Git/SDK configuration, Core method, response, state, HEAD, test or guard is patched. Exact initial generated-file bytes remain Core-created rather than being rewritten after registration. Fresh caller directories and all prior execution limits remain mandatory.

**Renewed decision: GO_REVIEWED_CONTROLLED_CORE_EXECUTION**, for a third fresh prepare and the same previously approved commands, with current integration.py SHA-256 **5d5a22f8af312d60bbf1a9d0ed463313259ae714003c674ea422ec441231542b**. run_demo.py remains a05e8af629803b2fdc01297ce24949f75607f294ce68a93ce2a5df81c7ccce55; runner and all protected bytes remain unchanged from their recorded bindings. Both failed roots remain BLOCKED; no state reset/reuse or previous failure erasure is authorized.

Independently retained second-failure digests: prepare_second.log ae6f23a0fd51d19b40912be65338cb735fda61d28be73277cf007a2561bca107; prepare_second_result.json c43daf72c783cdd38ce542ec6e96e75bcdbfc20b3090467a2363f9a04d938c33; prepare_second_core.json a537f10e61af8c3b4fc1d2ed814b504306dd980b1f98174b1d5b5eb113bc0f02. This decision is pre-execution permission for an exact reviewed fixture, not an acceptance result.
