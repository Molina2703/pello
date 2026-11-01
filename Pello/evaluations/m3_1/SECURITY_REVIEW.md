# M3.1 independent static safety review

Reviewer: `/root/static_safety`, independent of implementation and protected-test author. Date: 2026-11-01. **GO_OFFLINE_VERIFICATION_ONLY** for the exact candidate and four commands below, within the owner's M3.1 approval. No candidate import, compilation, tests, SDK/account call or M3 rerun was performed by this Reviewer before this verdict. Static GO is not a test result or evidence of provider acceptance.

## Reviewed identities and scope

* Production file: `athis_autopilot/product_planning.py`, SHA-256 `d5027a84e42b328c294fa833b35246fa07be75299875d47cb369e00ddbb05083` for the current CRLF worktree bytes. Its LF-normalized identity is the approved proposed candidate `8d930701ce2735e8e1179453349b3987cbe8acf8fc6dcc526c71216fb439e159`; the inspected Git diff matches the proposal's semantic changes.
* Protected acceptance: `tests/test_m31_schema_compatibility.py`, SHA-256 `39c473465a630f737766173295f507877cf86bcebbd4d2a843306a73ac4eb1d5`. The independent Tester recorded 21 methods and this identity before applying the production patch in `PROTECTED_HASHES.json`; no test correction is recorded.
* Approved unapplied proposal identity: `52a53ff5b0a3f4aaf01e0562ada78c0593b6916bb1d5ed6c0c6d3770946e158a`; preimplementation production identity `02e4da268ce779e5d36d8fff2e4821c0dcf9fa893ba18927ec58bddca52aa709`. No production file outside the authorized single-file scope is included in this GO.

The Reviewer inspected the actual diff, the new full acceptance module, proposal/report/test contract, original M3 schema rejection and relevant Core/parser/replay paths. Historical M2.2/M2.3/M2.7 scope and lineage mechanisms remain unchanged. The existing specification's safeguards remain requirements; static inspection does not prove their runtime success.

## Source findings

The implementation adds only a versioned schema projection and response parser inside existing Core. `strict-planning-output/1` makes every declared object property required recursively in the eleven inspected output models, removes default annotations from fresh schema dictionaries and refuses open objects/unknown contract versions. No global Pydantic configuration or historical local validator changes occur. Existing field types, nullable unions, references and constraints remain in the schema.

`_invoke` chooses the stored response contract on replay, preserving historical unmarked schema/hash behavior. It hashes, writes and supplies the same selected schema and journals the marker inside existing request JSON; no SQLite schema migration is added. Existing source/input/schema/role/profile correlation and unresolved-operation refusal remain. New wire `RequirementAnalysis.behavior_lineage:null` is converted only in parsed local data to omission; raw response strings/objects remain unchanged. Non-null malformed provenance still goes through existing strict validation and normalization. `reprocess_analysis` calls the same version-aware parser after its reviewed-analysis precondition. There is no new permission, issue-scope release, customer-approval inference, external operation or generated-code path.

The recursive projection is reviewed for the actual inspected schema shapes (`properties`, `$defs`, object items, `anyOf`), not certified as a universal arbitrary JSON-Schema converter. Offline tests must establish compatibility and safeguards for those shapes. Provider endpoint acceptance remains unverified until a later separately approved live submission.

## Test and dependency safety

The new module uses deterministic `CaptureBackend`, supplied capability fixtures, fixed synthetic input and `TemporaryDirectory` instances. It adds no SDKBackend/provider call, credential access, subprocess or generated business-code execution. Its direct SQLite mutations seed and corrupt **temporary test operations** to assess replay/recovery; they are not production records or claimed review approvals. Schema checks compare explicit independently specified invariants and constraints, include malformed controls and require existing local lineage/provenance refusals.

The existing focused planning/recovery groups use synthetic backends and disposable SQLite/Git state. Historical scope groups read retained original ParcelProof fixtures and write only temporary controlled roots; fresh-process replay invokes fixed Python source/entry points against those roots. If retained ignored fixtures are unavailable, report a blocker/error; do not regenerate them.

Full discovery includes existing SDK worker unit tests with fake clients or patched `Thread.run`, n8n transport/HTTP unit fixtures, local verification workers and deliberately failing/corrupt fixed source fixtures. These exercise repository-owned deterministic Python, including tiny prewritten fixture modules; they do not run fresh model-generated code or call a live SDK/customer system. The full suite is not “no subprocess”: existing Core Git and verifier subprocesses, fixed Python replay diagnostics and temporary bytecode tests are expected. These effects are within the owner's explicitly authorized offline suite, not permission for arbitrary business execution.

## Exact permitted execution

From the Pello project root, interpreter `.venv/Scripts/python.exe -B`, with `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`, `PYTHONPATH=tests;.`:

| Arguments after interpreter | Maximum duration |
| --- | --- |
| `-m unittest tests.test_m31_schema_compatibility -v` | 120 s |
| `-m unittest tests.test_product_planning tests.test_product_plan_recovery tests.test_planning_model_recovery tests.test_planning_graph tests.test_authorization_schema_contract tests.test_architecture_schema_contract -v` | 300 s |
| `-m unittest evaluations.m2_2.test_lineage evaluations.m2_3.test_security evaluations.m2_3.test_scope_acceptance evaluations.m2_7.test_acceptance -v` | 360 s |
| `-m unittest discover -s tests` | 600 s |

Before these commands, use an empty disposable **process-local** CODEX_HOME so worker unit tests cannot read the user's real SDK configuration. Clear inherited GIT_* redirection/config variables and apply process-local controls disabling system/global Git configuration, inherited attributes, hooks/templates and signing; all test repositories remain disposable. Do not change actual SDK configuration, global Git settings or Windows ACLs. Preserve the environment and restore it afterward. Record exact commands, outer exits, wall times, failures/errors/skips and timeouts in `evaluations/m3_1`; terminate timed-out process trees using existing safe process handling and retain their output.

Recheck the source and protected-test identities before execution and afterward. Historical protected tests/evidence and frozen M3 Trial01 assets remain outside write scope; source change naturally makes the old Trial01 **current-Core** hash differ, but must not alter its frozen manifest or original evidence. Logical Tester ownership and SHA-256 checks are integrity controls, not OS-enforced test protection.

## Decision boundary

No unresolved static defect was identified that prevents these exact offline commands. Any material executable correction requires renewed source review and hashes before further execution; the implementation responsibility cannot modify protected acceptance expectations. A failing mandatory check cannot be overridden by this GO or a later positive review.

This GO excludes live Codex/account/catalog calls, M3 Run02, original-operation reconciliation/reset, production databases, generated-code execution, C13 promotion, n8n/customer systems, deployment, push/merge and M4. It advances only an offline schema-repair evaluation. Final technical acceptance remains pending actual results and a separate independent evidence review.
