# M2.9 protected independent acceptance plan

Separate Tester prepared this plan, test_acceptance.py, test_m28_delivery.py and
negative_fixture.txt before integration implementation. Read AGENTS.md, the full
canonical PELLO_V1_PRODUCT_SPEC.md v1.3, the original ParcelProof brief at
evidence/phase3c3/heldout-i-spec.md, the entire corrected M2.8 protected suite,
probe, plan, manifest and component, M2.8 security/technical review, the actual
pipeline.py/pipeline_store.py/_turn implementation and trusted verification
worker. The complete original M2.9 request is the acceptance authority. No new
test, wrapper, fixture, adapter or component has been imported or executed at
this freeze. Execution requires separate exact-source security GO.

## Contract and bounded implementation interface

Only a fixed pre-existing reviewed M2.8 artifact may be materialized. Core stays
unchanged. integration.setup(existing_direct_temp_directory, failing=False)
returns the actual IncrementalPipeline, project ID and deterministic backend.
The caller creates an existing pello_m29_* direct child of the system temp root;
Core state is its runtime/ child. The backend substitutes fixed plan and artifact
copying for model behavior. Its calls list records planner/executor/reviewer.
Core create_pipeline, run_pipeline, _run_suite, _turn, _finish_review and
_checkpoint own actual state and verification. No method/result monkeypatch or
parallel state machine is permitted in this increment.

pins() and check_inputs() return the exact five-file M2.8 SHA-256 map embedded in
the protected tests. check_inputs rejects changed originals before dispatch.
check_prepared(core,pid) checks delivered component, artifact receipt and pinned
protected copies; it must reject drift. run_to_review catches only the named
SystemExit used for the explicit independent-review handoff, then obtains the
real Core pipeline_report. The genuine review operation remains IN_FLIGHT,
attempt VERIFIED, no response/review exchange/checkpoint and passed=false.
Resuming without an independent result must preserve Core's BLOCKED result.
No SQLite stage reset or manufactured Reviewer PASS is allowed.

The clean workspace contains exactly PRODUCT.md, .gitignore, ARTIFACT.json and
evaluations/m2_8/parcelproof_local.py. ARTIFACT.json names the pre-existing
M2.8 parcelproof_local artifact, exact implementation sha256 mapping, the five
protected_sha256 bindings, pre_existing=true, execution_authorized=false,
evidence_class="TESTED WITH MOCKS" and explicit limitations. This receipt binds
reviewed material; it grants no external authority.

## Protected real verifier layout

The suite root has test_m28_delivery.py and nested evaluations/m2_8 containing
the unchanged original test, fixed probe, plan, manifest and exact duplicate
component. There is no __init__.py. Unittest discovers the root wrapper only,
which imports the unchanged original class exactly once; it adds no test
methods, test subclasses, changed assertions or synthetic business results. A
small TestSuite.run guard validates before/after actual super().run in try/finally,
and load_tests loads the original class exactly once. It checks the clean-worker
path, exact inventory, all bound hashes,
receipt and before/after bytes. A fixed Path.cwd() precedence adjustment resolves
the parent component from the actual delivered clean workspace. Both original
test __file__ and loaded component __file__ are checked against their real
locations. There is no __file__ spoofing or repository component fallback.

The original restart probe legitimately executes the protected duplicate
component in a separate Python process. Its bytes equal the delivered reviewed
component exactly. This is disclosed duplicate-artifact verification, not a claim
that the child imports the parent workspace. The original sixteen tests remain
unchanged and all must execute: 16 passed, zero failed/skipped, successful=true,
materialized_integrity=true, source_integrity=true and no timeout. Core's genuine
trusted worker process and raw tests.json/tests.log must supply these results.

The negative project adds the separately hashed negative_fixture.txt verbatim as
test_m29_negative.py, with expected_tests=17. It contains one fixed self.fail
assertion and no component manipulation. The same sixteen original cases must
still pass; exactly one required test fails, producing Core FAILED/BLOCKED at
max_attempts=1, no independent-review backend call and no checkpoint. A genuine
failure is deliberately retained, not relabeled successful business behavior.

## All eighteen required cases

The ten grouped executable methods in test_acceptance.py cover these criteria;
the final method intentionally depends on a separate genuine demonstration.

| ID | Required acceptance evidence |
| --- | --- |
| T01 Artifact identity | Fixed original five-file map and receipt; actual delivered component SHA; modified delivered source rejects review allowance. |
| T02 Protected-test identity | Original corrected test/probe/plan/manifest hashes and unchanged wrapper SHA in protected Core acceptance; no __init__ or alternate discovery. |
| T03 Actual Core entrypoint | Exact IncrementalPipeline type and original run_pipeline/_run_suite definitions; native project/tasks/attempts/exchanges/operation/session records, native before/after snapshots. |
| T04 Controlled execution | Actual existing worker invocation, raw log includes T01-T16, raw tests.json counts16; tests create actual local SQLite, fresh processes and refusal outcomes. |
| T05 Authenticity limits | Origin independent_python, native observed snapshots and raw evidence match. Existing TESTED WITH MOCKS retained; output remains same-owner process evidence, not authenticated external evidence. |
| T06 Failure propagation | Separate fixed negative assertion actually fails after original sixteen pass; FAILED attempt, BLOCKED project, one-attempt budget, no Reviewer call or checkpoint. |
| T07 Corruption | Append harmless bytes only to disposable protected wrapper; actual Core detects suite hash drift before any backend call. Historical tests never mutated. |
| T08 Drift | Append harmless bytes only to disposable delivered component after verified execution; check_prepared rejects, normal Core resume blocks and no changed code executes. Original artifact remains unchanged. |
| T09 Durable state | Existing SQLite tables contain one correlated independent verification exchange; integrity_check=ok; reconstruct returns original project/config/tasks/attempts/exchanges/operations/checkpoints/sessions. |
| T10 Fresh process | Fixed python -B -c reader calls only reconstruct(root,pid), prints recorded state and matches same-process records exactly; database byte digest unchanged. |
| T11 Reviewer boundary | Actual Core review context contains source/diff/observed files/verification, no Planner/Coder narrative; no result initially. Separate Reviewer must inspect actual evidence and author the exact correlated raw operation response for the demonstration. Procedural separation is not authenticated production review. |
| T12 No escalation | Only local Python/Git declarations, no connection/resource credentials; receipt execution_authorized=false, existing source guards unchanged. |
| T13 Offline protection | A separate disposable manifest retaining isolated_offline_scope is rejected by unchanged create_pipeline before a new project exists. Existing M2.7 regressions also check original planning manifest behavior. |
| T14 Failure/interruption | Missing actual review response resumes to BLOCKED without repeat calls/approval. Unchanged Core regression tests additionally cover completed verifier recovery, verifier interruption without result, unknown in-flight operations and checkpoint interruption. |
| T15 Checkpoint | After separate review only: COMPLETE/APPROVED durable records, actual COMMITTED checkpoint snapshot equals verified after_snapshot, actual Git HEAD equals commit, Git show yields exact M2.8 component. No tests manufacture review. |
| T16 Regression safety | Six actual Core modules and five M2.8 files byte-pinned before/after every grouped case. Run unchanged M2.2/M2.3/M2.7 and Core/planning/recovery guard regressions separately; preserve raw counts/results. |
| T17 No external effects | Network/shell denial around integration/Core runs; original M2.8 guards all business imports/calls. Fixed bounded Python/Git processes only, disposable storage validation, original hashes unchanged. Separate static gate checks full dependency/command footprint. |
| T18 Claim accuracy | Actual Core retains TESTED WITH MOCKS and full_v1_complete=false, external integration NOT IMPLEMENTED, receipt pre_existing=true and authority=false. Reports must explicitly disclaim autonomous generation/correction, authenticated review, sandbox isolation and complete business/V1 delivery. |

## Genuine independent review and checkpoint condition

Tests may not return or write a Reviewer PASS. The separate Reviewer inspects
the actual paused Core review request, source, diff, original protected suite,
raw verifier files and native durable records. If justified, that Reviewer
authors the correlated raw codex_result.json for the same operation/session.
Normal _turn result recovery and _finish_review/_checkpoint consume it.
Root retains the genuine completed disposable demonstration and writes
demonstration.json with root=<Core runtime root>, project_id=<native ID>.
recorded_core.json is exactly reconstruct(root,pid), with project/config/tasks/
attempts/exchanges/operations/checkpoints/sessions and no pipeline_report writes.

The final T15/T18 method fails if demonstration files are absent, incomplete or
unapproved; this is expected before that real decision. It must not be omitted,
skipped or reported passed at the preliminary test stage. This test verifies the
recorded result; actual independence and evidence-based reasoning require the
separate human-readable review record. Core's stored origin string is not proof
of authenticated reviewer identity. Retain the demonstration until all final
acceptance and review checks finish.

## Approved-command proposal and evidence retention

Fresh security review must approve exact source hashes and commands first.
Proposed repository-root invocations use .venv/Scripts/python.exe -B, with
PYTHONDONTWRITEBYTECODE=1, PYTHONUTF8=1, PYTHONPATH=tests;. for trusted regressions:

* python -B -m unittest evaluations.m2_9.test_acceptance -v (after genuine demo).
* python -B -m unittest evaluations.m2_8.test_acceptance -v.
* python -B -m unittest evaluations.m2_7.test_acceptance evaluations.m2_3.test_scope_acceptance evaluations.m2_3.test_security evaluations.m2_2.test_lineage evaluations.m2_2.test_integration evaluations.m2_2.test_parcel_persistence tests.test_planning_graph tests.test_planning_increments tests.test_planning_acceptance tests.test_planning_diagnostics tests.test_product_plan_recovery tests.test_product_plan_approval.
* python -B -m unittest tests.test_pipeline tests.test_pipeline_worker tests.test_phase2_messages tests.test_phase2_integration tests.test_phase2_bridge tests.test_phase2_worker -v.
* python -B -m unittest discover -s tests (complete existing regression suite).

The standalone delivery wrapper must never be discovered in the repository; it
runs only inside the unchanged Core worker's clean copied trees. Never rerun an
old M2.8 evidence-writing wrapper: capture new stdout/stderr/results only under
M2.9. Root's harness must record actual command, exit, wall duration, timeout and
counts; preserve every failed/incomplete run. Do not count BLOCKED, SKIPPED or
incomplete as PASS. The worker controls its existing 30-second timeout, original
probe 20 seconds, reconstruction 20 seconds and fixed Git reads 10 seconds.

This plan/test/wrapper/negative fixture are frozen in protected_hashes.json.
The manifest cannot hash itself. Root must independently retain its SHA-256 and
compare all five bytes before/after Coder and all runs. Tests also pin existing
Core/M2.8 sources. Any legitimate Tester correction needs a documented reason,
new freeze and separate pre-execution review; Coder cannot redefine success.

These controls use the same owner authority. Runtime patches, byte hashes,
read-only file modes and separate reasoning contexts are not OS confinement or
separate principals. No network, n8n, external agency, real credentials/customer
data, production Reviewer ingestion, arbitrary generated program, deployment,
Windows ACL/global SDK change or external business operation is authorized.
ParcelProof P-7, live submission/authority and positive recovery blockers remain.
This demonstrates pre-existing artifact integration and actual Core verification
only; canonical V1-01/02/04/13/19/20 remain broader unproven targets.
