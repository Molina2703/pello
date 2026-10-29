# Independent semantic review — M2.7

Reviewer context: separate semantic_review agent session. Inspected AGENTS.md, canonical PELLO_V1_PRODUCT_SPEC.md v1.3, complete original ParcelProof source, M2.6 source analysis/gate and M2.1 candidate requirements, W05 increment and every W05/W08 proposed criterion. The coordinator supplied a proposed representation; its statements were treated as claims and checked against source and candidate. This is independent reasoning on shared owner-writable files, not OS isolation, authenticated production review, customer approval or a production scope decision.

## Source interpretation

Original authority is evidence/phase3c3/heldout-i-spec.md. Line 22 identifies unknown agency contract and duplicate-lodgement behavior, then says: “These block live submission, not local checks.” Line 24 requires exact principal authorization of package version, project, parcel set and destination; explicitly grants no execution permission; invalidates authorization after changes; rejects stale/unauthorized packages without rebuilding. The same paragraph requires preservation of rejected/received/registered/unknown outcomes, explicit agency registration evidence, unknown timeout classification, documented resolution before another attempt, no automatic retry, and attempted-package/authorization links. Line 31 requires history and evidence to survive restart. Line 17 preserves incompatible A–B/C–D claims and blocks positive P-7 approval/submission while allowing independent review.

Normalized R32 says “Permit another attempt after a timeout only after documented resolution of the unknown outcome, while retaining the ordinary package-approval and authorization prerequisites.” A genuine narrower obligation is to refuse another attempt when documented resolution of that prior unknown outcome has not been established. This is the negative necessary-condition branch of R32. Implementing that refusal does not require inventing acceptable positive evidence or a resolver. Local behavior must not turn arbitrary notes, a resolved flag or elapsed time into established resolution, clear unknown history, return successful recovery, or dispatch.

The original composite REQ-2504701e6d3a includes unknown classification/history and prevention of automatic or unauthorized repeats. It is correctly source_related to R32 as a whole: history and timeout classification are not literal subdivisions of R32's repeat prerequisite. Its relationship must not be relabeled to obtain a release.

## Coverage assessment

| Source obligation | Existing coverage | Narrow representation / owner | Restriction |
|---|---|---|---|
| Outcome classes and attempted package/authorization links (24) | REQ-84510ef4d5fe; W05-AC05/07/10 | Remains original W05 behavior | No fabricated observed outcome |
| Unknown timeout; no automatic retry (24) | REQ-70cc26e44095; W05-AC07 | Remains original W05 behavior | No transport or retry |
| Receipt is not registration/ownership; explicit evidence (22,24) | REQ-4449728ccdd6; W05-AC05/06 | Remains original W05 behavior | No invented registration evidence |
| Refuse another attempt without established documented resolution (24) | R32 and W05-AC07 | New decomposition of R32 on W05 | A narrow nonapplicability decision may exclude missing positive resolution procedure only for this refusal association |
| Acceptable positive documented resolution, resolver, duplicate behavior (22,24) | Original R32; W08-AC01/02/03/07/11 | Original R32 remains W08 | ISS-bf95e4f6bde7 unresolved |
| Current approval and exact authorization; stale/mismatch rejection (19,24,26) | REQ-3e5173a00d0d; REQ-81d8c8fd191a; W05-AC01-04 and W08-AC03-05 | Remains W05 control / W08 integration | Resolution does not authorize attempt |
| Restart and history preservation (31) | REQ-27ff0d0836a6; W05-AC10, W08-AC09 | Global requirement plus both local and integration criteria | Unknown must survive restart |

Keeping the old composite unchanged and source_related in accepted analysis, with a retained W08 association, is acceptable only as explicit redundant integration coverage: W08 consumes and verifies W05-provided safeguards. W08 already requires W05 controls/history, preserves original unknown history, denies absent resolution and forbids automatic retries (AC02/06/09). The coverage documentation and revised candidate must expressly state this integration role. It would be misleading to claim W08 is the sole location implementing local unknown/history behavior. The original local behaviors remain independently covered by their original W05 requirements and criteria. This is an explicit association correction with complete duplicate coverage, not erasure of an issue.

## Decision and limits

SEMANTICALLY_SUPPORTED, conditional on the actual revised candidate preserving the coverage and boundaries above. No WorkNode split is needed: W05-AC07 already confines its obligation to unknown/refusal and expressly leaves positive evidence admissibility pending; W05's other criteria cover independent controls, history and overview. W04 remains its prerequisite. The proposed exact local DOES_NOT_APPLY concerns missing positive evidence/resolver/duplicate procedure only, and must not propagate to W08 or original R32. Source coverage and refusal semantics justify it; a fixture reviewer string alone does not.

W06 must retain R19/P-7 and both incompatible R18 claims. W07 retains agency, credentials, resources and authorization. W08 retains original R32, the composite source_related inherited hit and all agency/recovery gates. execution_authorized=false. These statements are semantic acceptance conditions, not an assertion that implementation, persistence, adversarial checks, final tests or real business software have passed. Technical review must verify the actual candidate and trace separately. This review does not authenticate a production Reviewer or authorize external execution.

## Final candidate inspection

Reviewed actual evaluations/m2_7/fixture.py and generated temporary SQLite-normalized candidate, rather than relying on the coordinator's description. New requirement REQ-d629a771df52 reads: “Refuse another attempt while a prior timeout outcome lacks documented resolution; preserve the unknown outcome and grant no positive retry eligibility.” Its lineage is decomposition of unchanged original R32 and inherits ISS-bf95e4f6bde7. Its acceptance implication explicitly excludes transport, positive evidence admission and loss of unknown history. Source citation is the complete timeout/resolution/no-automatic-retry sentence from line 24.

The old composite requirement and source_related lineage remain unchanged; its association is explicitly retained on W08 with the business rule “Integration verifies W05-provided composite safeguards; W05 retains local implementation.” W08-AC02 references that composite. W05-AC07 replaces only the old composite identifier with the narrow decomposition while retaining original timeout and outcome requirements and its full refusal expectation. This accurately separates source duties without manufacturing a decomposition of the old composite.

Independently exercised setup/scoped/reconstruct using a temporary directory and trusted fixture code only: with W01-W03 synthetic completion, W05 retained dependency:W04; with W01-W04 synthetic completion and exact synthetic offline review, W05 had no effective blockers. Ordinary production reconstruction retained specification:ISS-bf95e4f6bde7 on W05. W06 kept R19, W07 retained agency resources and authorization, W08 retained R32 plus its original external/dependency gates. execution_authorized was false. This validates the candidate's semantic applicability and observed planning distinction, not W05 business implementation or an authenticated Reviewer.

Final semantic verdict: SEMANTICALLY_SUPPORTED for this exact offline candidate and exact narrow refusal association. No commercial resolution, retry authorization, external confirmation or source authority is fabricated. Full technical acceptance and test integrity remain for the technical Reviewer.

Reviewed fixture.py SHA-256: f2af17fb7ad3928ec5c037ebf86f452962165975b2ba3c04ee8ada117985e636
