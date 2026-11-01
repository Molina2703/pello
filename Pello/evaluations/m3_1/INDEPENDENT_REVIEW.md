# Independent M3.1 final technical review

Reviewer responsibility: `/root/static_safety`, separate from implementation and protected acceptance author. Date: 2026-11-01. **TECHNICALLY_SUPPORTED — M3_1_OFFLINE_SCHEMA_REPAIR_VALIDATED**, bounded to the exact authorized source and offline evidence below. All four mandatory commands completed successfully. This review supports the ordinary local checkpoint authorized by the owner; the checkpoint itself was not yet observed when this verdict was written. No live provider acceptance, M3 blind-planning success or production-safe autonomous execution is claimed.

## Reviewed change and contract

The original Trial01 evidence records HTTP 400 `invalid_json_schema`, naming absent required-property entry `behavior_lineage`, before an interpretation or plan existed. Captured schema independently shows that omission; the proposal also identified nested optional `RequirementDraft.priority` and `AssumptionDraft.approval_status`. This is a demonstrated boundary compatibility defect, not justification to alter business requirements or weaken provenance.

The actual single-file production diff implements `strict-planning-output/1` as proposed. It generates a fresh schema, recursively removes defaults, requires all declared object properties and rejects open objects/unknown versions. It preserves inspected model types, references, nullable unions and constraints without changing global Pydantic settings. The same selected schema feeds request hash, output-schema.json and backend submission. Existing request JSON stores the contract marker; there are no new tables, columns or migration.

Only the new versioned RequirementAnalysis wire response maps explicit top-level `behavior_lineage:null` to canonical local omission. This mapping does not invent lineage or erase malformed non-null data. Historical local explicit-null rejection, no-lineage serialization, exact source quotation/parent/version checks and inherited issue rules remain. Raw model responses are unchanged. `_invoke` replay chooses the historical unmarked schema/parser or the new marked contract, preserving correlation hashes and refusal of unresolved operations. `reprocess_analysis` uses the same version-aware parser behind its existing reviewed-analysis/source preconditions. Trusted request-state identity remains a local assumption, not hostile-owner authentication.

No production file outside `athis_autopilot/product_planning.py` is changed. Existing STOP, budget, graph, review, scope and external execution restrictions remain in source. The source identity inspected before runtime and after all four commands is `d5027a84e42b328c294fa833b35246fa07be75299875d47cb369e00ddbb05083` (CRLF worktree); LF-normalized bytes match approved proposed identity `8d930701ce2735e8e1179453349b3987cbe8acf8fc6dcc526c71216fb439e159`. No semantic candidate correction was required after the static GO.

## Protected acceptance and actual results

Independent Tester froze 21 methods before production application, test SHA-256 `39c473465a630f737766173295f507877cf86bcebbd4d2a843306a73ac4eb1d5`. The hash still matches after execution and no correction is recorded. The suite independently assesses all eleven inspected output schemas, malformed controls, nullable and local semantics, raw immutability, schema identity, source-grounded lineage, corruption refusals, legacy/new replay, interrupted saved-result recovery, reprocessing and retained controls. It is not merely a snapshot of the helper's own result. Synthetic unit records are explicitly fixtures, not claims about production or Trial01 history.

The Reviewer inspected each actual result.json and unittest transcript; the following are fresh M3.1 observations, not inherited historical counts. Full discovery overlaps the focused suites and counts are not added into a supposed unique total.

| Run | Actual unittest result | Wall / unittest time | Exit / timeout |
| --- | --- | --- | --- |
| `acceptance` | 21 PASS | 13.8962234 s / 11.727 s | 0 / none, 120 s bound |
| `planning_recovery` | 58 PASS | 29.4006461 s / 27.735 s | 0 / none, 300 s bound |
| `historical_safeguards` | 28 PASS | 30.3637811 s / 28.845 s | 0 / none, 360 s bound |
| `full_suite` | 301 PASS | 291.5152989 s / 289.414 s | 0 / none, 600 s bound |

All four transcripts end OK with no recorded fail, error or skip. Historical M2.2/M2.3/M2.7 safeguards actually ran, including source/issue/version refusals, source-bound offline scope, conservative production reconstruction and offline-manifest execution rejection. The retained ignored ParcelProof input was available; it was not regenerated. The full suite executes existing deterministic fixture modules and verifier subprocesses, with mocked SDK/HTTP/client paths, not new model-generated code or external business operations. The scoped environment recorded empty disposable CODEX_HOME, process-local Git controls and the required Python settings. No SDK trial or provider probe was part of these commands.

## Preservation and evidence limits

This Reviewer independently rehashed all 3,345 entries of PREEXISTING_HASHES.json after the runs: only the authorized production file changed; no pre-existing file was missing. The ignored original response still hashes to `3f808e410422c2c6304a9a40882d5572e50d51ec338fc784d1bb771fc82a23e5`. Historical evidence, protected tests and frozen Trial01 files remain unchanged. The new production code naturally differs from Trial01's old frozen Core hash; the original freeze and blocked-operation evidence were not rewritten to conceal that difference.

The review inspected source, exact diff, test expectations and actual outputs and performed read-only byte hashing. It did not edit implementation/tests, invoke SDK, run a second trial or redundantly rerun already complete mandatory commands. Independence is procedural reasoning separation under a shared owner, not OS-separated authenticated principals. Hashes and tests do not establish arbitrary-code isolation.

The recursive transformation is established for the eleven inspected model shapes; it is not a general certificate for every future JSON Schema keyword/model. Local tests demonstrate strict required/closed-object structure and compatibility semantics, but cannot guarantee actual Codex endpoint acceptance, future schema constraints or model behavior. Unsupported customer-approval provenance in an eventual model output still needs independent semantic review; absence of lineage grants no approval, authorization or scope release.

## Final decision and next boundary

No unresolved defect remains within the authorized offline repair contract, and no mandatory failing test is being overridden. The result is **M3_1_OFFLINE_SCHEMA_REPAIR_VALIDATED** with the limits above. The parent may create the authorized local checkpoint and record its actual identity; no push or merge is supported by this verdict.

A separately authorized M3 Run02 requires a new run identity, root/project/session, new source/dependency manifest, exact executable safety review and explicit model/budget/runtime scope. Preserve the original blocked Trial01 and its charges; do not reset, upgrade, reconcile or rerun that operation as part of this repair. Reusing the byte-identical business source and rubric must be disclosed as a subsequent run after schema repair, not relabeled a first untouched exposure. Provider acceptance and the complete independent blind-planning verdict remain to be demonstrated. M4, C13 production promotion, external operations and M2.10 remain outside scope.
