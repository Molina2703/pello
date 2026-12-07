# M3.1 structured-output repair proposal

Status: PROPOSED ONLY. No production modification, proposed-code execution, test execution, SDK/account call or M3 rerun. Existing-model schema generation was inspected offline without constructing Core, opening a project database or creating a backend. Trial01 remains M3_TRIAL_BLOCKED, with its raw harness outcome and frozen artifacts untouched.

## Root cause and affected path

Branch `codex/pello-phase3c`, HEAD `a5b9019780bb7900a8cd72caea1c9b422833d12a`; existing tracked tree clean and untracked work preserved. Source identity and the exact unapplied diff are in [PROPOSAL_IDENTITIES.json](PROPOSAL_IDENTITIES.json) and [PROPOSED.patch](PROPOSED.patch).

`ProductPlanningCore.understand` calls `_invoke(..., RequirementAnalysis)`. `_invoke` hashes `model_json_schema()`, writes output-schema.json and passes that same schema through SDKBackend.run → engines.run_codex → codex_worker.main → `thread.run(output_schema=...)`. The installed SDK forwards the supplied JSON object; the inspected path does not convert optional fields into the provider's required-property form. `_invoke` later validates raw final_response with the original model, and `reprocess_analysis` separately reparses that raw response. All these paths must agree.

The actual Trial01 HTTP400 names behavior_lineage: the root exposes this optional/defaulted field in properties but not required. Offline generation also found nested RequirementDraft.priority and AssumptionDraft.approval_status omitted from required. Fixing the root alone leaves two further strict-schema incompatibilities in the same response. Every object already has additionalProperties=false through Message(extra=forbid, strict=True).

Official [Structured Outputs documentation](https://developers.openai.com/api/docs/guides/structured-outputs) requires complete required lists and closed objects, permits nullable optional-value representation, nested anyOf and references, and documents size/keyword restrictions. These rules support the diagnosis; only Trial01's root-field rejection is live observed. Documentation-level compatibility is not a guarantee of Codex endpoint acceptance. No model substitution is proposed.

## What absence means

Lineage is an optional typed extension for declared decomposition/source-related behaviors; it is not compulsory evidence for every ordinary requirement. `normalize_analysis` explicitly supports no lineage and preserves that legacy representation without adding markers. The unchanged historical test `evaluations/m2_2/test_lineage.py::test_legacy_serialization_is_unchanged` requires this. Requiring invented lineage for all new business specifications would change semantics and invite fabricated provenance.

When lineage is declared, its schema_version must be the strict integer1, behaviors and obligations must be nonempty, parents must be original known requirements, source IDs and exact quotations must match actual source, and inherited blocking issues must survive normalization/reload. `validate_planning_input` cross-checks normalized markers/declarations and issue inheritance; `planning_contracts.validate_architecture` revalidates marked data. `issue_scope.py` consumes exact bound lineage only inside the existing restricted offline boundary. No consumer treats an absent lineage value as a scope release.

Direct local RequirementAnalysis, AcceptedAnalysis and Requirement validators intentionally reject explicit null lineage/version markers as incomplete migrations. Their omission-versus-null distinction and historical protected negative tests must remain intact. Empty object, empty behaviors, malformed versions, unknown parents and invented quotations are not legitimate absence and must never be converted into absence.

## Selected smallest source-compatible correction

Change **only athis_autopilot/product_planning.py** as exactly proposed in PROPOSED.patch:

1. Add a small response-schema projection inside existing Core: for new `strict-planning-output/1` requests, generate fresh schema dictionaries, remove default annotations and list every property as required recursively, including definitions. Require existing additionalProperties=false rather than silently inventing an open-object restriction. Preserve types, null unions, enum/const, references, field names and validation bounds. No global Message/model schema override.
2. Specify behavior_lineage:null as an explicit **wire-only absence sentinel** for this versioned request. Decode that single top-level sentinel to the already legal local omission before unchanged RequirementAnalysis validation. Keep raw SDK response bytes/journal untouched. Do not erase malformed objects, version markers or nested provenance. Ordinary priority:null is already locally valid; assumption approval_status remains the fixed not_customer_approved literal. Local/controlled fixtures may still omit optional fields as before; missing lineage does not acquire provenance. Remote generation is constrained by its complete required schema, not a fabricated default object.
3. Journal `response_contract` in the existing request JSON and hash/write/submit the **actual wire schema**, using the same object for all three. No new SQLite column/table. Existing operations without this marker retain the exact original schema/hash and parser. Unknown contracts block. This matters because historical completed responses must remain replayable, while Trial01's unresolved request must not be silently upgraded or resubmitted.
4. Use the same version-aware response parser in `_invoke` and `reprocess_analysis`. This second raw-response consumer would otherwise reject a new legitimate null sentinel after restart/corrective reprocessing. Persisted normalized analysis still omits lineage/markers when absent; nonempty lineage still runs every existing source/inheritance check.

This is a representation change at the model boundary, not permission to lose known provenance. Contract identity is correlation metadata within trusted Core state, not authentication against a hostile owner. Existing correlated source/version/schema checks and history remain in force. Global null acceptance, fake empty lineage, unconditional lineage requirements, changing historical validators or disabling strict output were rejected as larger or semantically unsafe alternatives.

## Complete schema inspection findings

The following table records **current**, not patched, schemas. Every nested definition/items/anyOf branch was visited. Counts describe each generated response schema including its definitions. Expanded object depth follows local references; repeated schema references do not imply extra business entities.

| Actual stage / model | Object properties / max object depth / enum values | Required completeness and nullable behavior |
| --- | --- | --- |
| understand / RequirementAnalysis | 48 /4 /36 | Missing root behavior_lineage, RequirementDraft.priority, AssumptionDraft.approval_status. Three default annotations. Lineage nullable on wire but explicit null rejected locally; priority null locally accepted. |
| independent interpretation review / AnalysisReview | 8 /1 /18 | Complete; no optional/defaulted fields. Local PASS evidence gate remains. |
| architecture and bounded architecture correction / ArchitectureProposal | 16 /2 /2 | Complete, including WorkNode; no null/default mismatch. |
| increment generation and revisions / FunctionalIncrements | 18 /2 /2 | Complete, including FunctionalIncrement; no null/default mismatch. |
| whole/batched contracts / IncrementContracts | 17 /3 /10 | Complete, including TechnicalContract and AcceptanceCriterion; state is proposed literal. |
| model decisions / TaskModelAssignments | 26 /3 /32 | Complete, including ModelProfile and FailureEvidence. previous_configuration and failure_evidence are required nullable fields already; initial/adaptation validators constrain their combinations. |
| optional read-only profile capability check / CapabilityProbe | 1 /1 /0 | Complete; integer bounds remain. This is not part of mandatory plan_product. |
| independent engineering review / EngineeringReview | 7 /1 /15 | Complete; local evidence gates remain. |
| IncrementalPipeline planning / PipelinePlan | 7 /2 /0 | Complete, including PlannedIncrement; separate execution pipeline inspected for coverage, no patch proposed there. |
| IncrementalPipeline review / IncrementReview | 6 /1 /8 | Complete; no patch proposed. |
| IncrementalPipeline Coder reply / ExecutorReply | 6 /1 /0 | Complete; inspected only, no executor execution authorized. |

All inspected roots are objects; no root anyOf, open object, dangling local reference, allOf/oneOf/not/conditional/dependent-schema construct or arbitrary dictionary was found. Nested anyOf appears for the declared nullable fields. $defs/$ref, enum, const, pattern, minimum/maximum, string/array bounds and annotations occur; source-grounding and other cross-field semantics still require local validators. Under the fetched documented non-fine-tuned subset, no further definite incompatibility was identified; defaults are removed defensively on new wire schemas, not claimed to be the live observed error. The selected model is not asserted to support every constraint until a separately authorized live submission succeeds. Fine-tuned-model restrictions must not be extrapolated into a new model choice.

Largest current property count48, expanded object depth4 and enum count36 are below documented5000/10/1000 limits. Maximum measured combined property/definition-name/enum/const text across these responses is1141 characters, below120,000. No enum approaches the special250-value threshold. These are measured schema structure counts, not prompt/token measurements or provider certification.

AcceptedAnalysis, Requirement and PipelineManifest are persistence/input models, not submitted as output schemas by the inspected planning paths; their optional legacy markers deliberately retain existing local serialization. ScopeReview is an offline scope contract, not production model ingestion. Frozen Trial01 Receipt/Grade schemas belong to that unmodified evaluation harness, use required closed objects and are outside the proposed source patch. They are not silently changed.

## Regression and approval boundary

See [TEST_PLAN.md](TEST_PLAN.md) for focused cases and proposed commands. No new executable test was created or run in this task. Only existing-model introspection and source inspection were performed; no candidate patch import, compilation or application is claimed. Implementation needs explicit approval for the one production file and a new offline test file, followed by independent review and the proposed offline checks in disposable environments. Preserve historical tests unchanged.

No data migration is needed. Old requests keep old schema identities and explicit-null rejection. Trial01 remains IN_FLIGHT/charged with no completed response; nothing here reconciles or resets it. A new code version necessarily invalidates Trial01's frozen Core hash for future execution. Do not edit that manifest. After approved implementation and independent verification, prepare a separate Run02 identity and fresh project/session/root under a new manifest and runtime GO, reusing byte-identical BUSINESS_SPEC.md and PRIVATE_RUBRIC.md. Label it a subsequent run after schema repair; never overwrite Trial01 or call it its first untouched exposure. No fresh SDK execution is requested as part of this implementation/offline approval.

Remaining risks: provider acceptance is untested; versioned null decoding depends on trusted existing request state; coordinated same-owner editing remains outside current trust guarantees; source grounding is validated only to existing exact-anchor/inheritance rules and is not automatically semantically certified. Legacy records that predate schema hash fields retain their existing refusal behavior. New unknown contract markers must fail closed. The added helpers must be tested against nested field names/default annotations without mutating cached model schemas.
