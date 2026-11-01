# M3.1 offline schema compatibility repair

**M3_1_OFFLINE_SCHEMA_REPAIR_VALIDATED**, bounded to the reviewed local implementation and actual offline results. Provider acceptance is not demonstrated. No SDK/account/catalog call, M3 rerun, generated business-code execution, production SQLite change, C13 release or external integration occurred.

## Change and identities

Starting branch codex/pello-phase3c, HEAD `a5b9019780bb7900a8cd72caea1c9b422833d12a`, no tracked edits; prior untracked work retained. The owner authorized production changes only to `athis_autopilot/product_planning.py`, the new test module and evaluation evidence. Source identity matched the approved base and the patch applied cleanly. No semantic correction to the proposal or protected-test correction was needed. The Git worktree conversion to CRLF explains the raw source identity differing from the proposal's normalized LF identity; actual normalized bytes match exactly.

Only one production file changed, with54 inserted and6 removed lines. The exact change is in [SOURCE_DIFF.md](SOURCE_DIFF.md). New request contract `strict-planning-output/1` creates a fresh closed-object wire schema with every property required, including nested fields, while preserving constraints/types/references/nullable unions and excluding default annotations. The exact wire schema is hashed, written and submitted consistently. A request JSON marker selects its version without a SQLite schema change.

Only new wire RequirementAnalysis `behavior_lineage:null` is decoded into canonical absence. Direct local/historical explicit-null rejection remains unchanged. Invalid/malformed lineage is not erased; valid source quotations, original parents, normalized markers and inherited issues remain checked. No absence becomes provenance, customer approval or a scope release. Raw responses are untouched. Both `_invoke` and `reprocess_analysis` use the same version-aware parser. Unmarked historical requests retain their original schema/hash/parser, and unresolved operations cannot be upgraded or retried.

* Preimplementation source: `02e4da268ce779e5d36d8fff2e4821c0dcf9fa893ba18927ec58bddca52aa709`.
* Actual reviewed/tested source: `d5027a84e42b328c294fa833b35246fa07be75299875d47cb369e00ddbb05083`.
* LF-normalized source: `8d930701ce2735e8e1179453349b3987cbe8acf8fc6dcc526c71216fb439e159` (matches proposed candidate).
* Independent Tester's new21-method acceptance module: `39c473465a630f737766173295f507877cf86bcebbd4d2a843306a73ac4eb1d5`, frozen before patch application. See [PROTECTED_HASHES.json](PROTECTED_HASHES.json) and [TESTER_CONTRACT.md](TESTER_CONTRACT.md).

## Actual verification and independent responsibilities

The independent Tester authored/froze the new module before implementation. A separate safety Reviewer inspected the exact source/test bytes, imports, deterministic backend, subprocess/effect boundaries and replay paths before authorizing offline execution. It found no blocking defect for the four bounded commands; [SECURITY_REVIEW.md](SECURITY_REVIEW.md) preserves the exact scope and hashes. The implementation responsibility did not alter acceptance expectations.

Actual results: new acceptance21PASS; existing planning/recovery58PASS; historical M2.2/M2.3/M2.7 lineage/scope28PASS; full repository discovery301PASS. Every command exited0 with0 failures/errors/skips and no timeout. Results overlap and are not additive distinct coverage. Exact commands, timings, exit codes and raw stdout/stderr are in the per-run directories and [TEST_RESULTS.md](TEST_RESULTS.md). Full discovery excludes evaluation folders, which the required historical command covers separately. The full run finished on2026-11-01 at13:40:24 America/Bogota (18:40:24Z).

New acceptance checks independently inspect all11 schema models and negative controls; compare persisted hash/artifact/submitted schema; preserve valid provenance and reject fabricated/malformed entries; verify wire-only absence and raw immutability; exercise new/legacy replay, saved-result recovery, missing/mismatched/unknown identity rejection and reviewed-history reprocessing; and retain source/STOP/budget/context/graph/review gates. These use synthetic unit responses and disposable actual Core SQLite/Git, not actual provider outputs or fabricated production event histories. The independent final Reviewer inspected code, immutable expectations, actual logs and preservation evidence; [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) gives the bounded verdict. A review does not substitute for the passing mandatory checks.

## Preservation and checkpoint

Before implementation,3345 pre-existing tracked/untracked files were inventoried. After verification,3344 matched byte-for-byte and the only changed baseline file was the explicitly authorized production source. No baseline file was missing. Historical tests and original M3 preparation/execution evidence remained unchanged; the retained ignored ParcelProof source fixture also matched its recorded hash. [PREEXISTING_HASHES.json](PREEXISTING_HASHES.json) and [PRESERVATION_AUDIT.json](PRESERVATION_AUDIT.json) record exact identities.

The original Trial01 frozen manifest is unchanged; its41 other entries still match, while the current Core source now differs as explicitly authorized. That is not an alteration of the historical manifest or failure result. Trial01's preserved blocked operation was not reset/reconciled. It remains M3_TRIAL_BLOCKED, with its original raw harness outcome retained. No future execution may bypass its old source hash check or relabel it as successful.

Local checkpoint is created only after the final independent review and staged-scope check. The containing commit can be reconstructed with `git log -1 -- Pello/evaluations/m3_1/REPORT.md` from the parent repository; the exact post-commit SHA is recorded in CHECKPOINT.json. No push or merge is performed. Pre-existing untracked proposal, M3 Trial01 and other directories are preserved rather than swept into the checkpoint.

## Limits and next boundary

This establishes offline compatibility of the projected schema with tested structural expectations and unchanged local business safeguards, not live provider acceptance or semantic correctness of an unseen plan. Exact source evidence/inherited-issue validators do not themselves certify every possible semantic provenance claim. Version metadata correlates trusted local operations and is not hostile-owner authentication. Test protection is procedural ownership plus hashes, not OS isolation. Existing same-owner/runtime confinement and C13 business/integration limitations remain.

The approved offline suites include pre-existing fixed trusted fixture-code execution in verifier subprocesses; none executes model-generated business output. No unavailable historical fixture was regenerated or treated as a PASS. Tests do not establish safety for arbitrary generated code.

See [NEXT_STEP.md](NEXT_STEP.md): after this verified repair, only a separately frozen, safety-reviewed and owner-authorized **M3 Run02 after schema repair** may reuse the unchanged business source/private rubric with fresh project/session/state. This increment stops before that live boundary.
