# M2.3 report

**VALIDATED_OFFLINE_SCOPE_MECHANISM**, limited to the controlled offline fixture. No production review ingestion is enabled and complete C13 repair is not claimed.

Starting Git root: `C:/Users/USUARIO/OneDrive/Documents/ChatGPT/DESARROLLO PELLO`; source working directory `Pello/`; branch `codex/pello-phase3c`; starting HEAD `e227c9122a24998f8e09c4c6827befc99b3a3888`. Pre-existing untracked M1.5 and other user files were preserved. Gate outcome was GO_OFFLINE_ONLY: the actual candidate W04 uses derived R19 only, but owner-level state/code write access prevents production trust. Historical W04 still linking original R19 is not silently changed.

Implemented a bounded `issue_scope/1` data contract, explicit isolated harness context, exact per-call source/analysis/revision/node/evidence validation and effective-hit subtraction. Existing M2.2 inheritance and issue records remain intact. Optional offline input is threaded through architecture/increments/contracts/diagnostics/assembly; ordinary production persistence/reconstruction never loads scope decisions. Offline manifests are marked and refused by execution creation/resume. The existing temporary SQLite operations table stores review/stages/result records; no new table/migration is needed. The fake Planner/analysis-review fixture setup is distinct from the independent semantic review. Real normalization, Core storage and a fresh-process reconstruction are exercised.

| Controlled scenario | W04 effective result | Other protection |
|---|---|---|
| No decision; W01–W03 synthetically complete | `specification:ISS-f1ee3142ec14`; blocked | Baseline M2.2 |
| Valid reviewed local decision; no dependencies complete | dependency W01/W02/W03; blocked | Original issue remains in analysis/provenance |
| Same decision; W01–W03 synthetically complete | no blockers; ready for protected-test preparation | `execution_authorized=false` |
| Positive conditional branch | W06 retains P-7 issue and pending W04 | Original R19/R18 unchanged |
| Other branches | W05 retains R32; W07/W08 retain agency/resources/authorization/dependencies/recovery | No R32 repair |
| Manipulated provenance | Decision rejected; baseline blocker remains | No fallback exclusion |

Assembly begins with an empty completed set; the trace validators and manifest inspector separately receive explicitly synthetic W01–W03 completion. Readiness differences reflect those inputs rather than contradictory issue results. `functional_trace.json` records exact blockers/states; `persistence_evidence.json` records exact before/after digests, source/decision bindings, fresh-process exit and unchanged table list. An additional synthetic LOCAL/VENDOR case demonstrates the same mechanism without ParcelProof production identifiers. A node carrying both original and derived R19 remains blocked because the original hit is not excluded. Both incompatible claims and all original requirements/issues remain present.

The independent semantic review found direct source permission for this exact local distinction; technical review found no unresolved safety defect within the declared offline boundary. Details and limitations are in REVIEWER_REPORT.md and TRUST_BOUNDARY.md. Same-owner arbitrary code/database/witness or marker-free artifact rewrites are outside the claim. Current production records remain conservative.

Context measurement uses existing packing unchanged: legacy prompt 45,737 characters; mixed prompt 53,714, within 55,000. All 37 marked rows are invalid under v1 (original provenance parents must remain unmarked); a diagnostic all-marked control is measured but never used for readiness. No valid fully marked analysis is demonstrated. See context_measurements.json. Existing schema null mismatch and live SDK schema compatibility remain unresolved; no inference call was made.

Test commands, statuses, hashes and final full-suite outcome are recorded in TEST_RESULTS.md. This result proves controlled local scope separation only; it does not prove arbitrary autonomous split generation, production trusted review, implementation of the planned business behavior, external permission or completion of a WorkNode.

Verification completed: final targeted run 129 tests passed (51.891 seconds; exit 0). Full repository discovery completed with 280 tests passed (275.189 seconds; exit 0; 277.141 seconds wall), within the 300-second bound. No mandatory security failure remains.

After the full run, standalone inspector metadata was labeled explicitly offline-only; the final 51-test M2.3/pipeline/worker/diagnostic set passed on that metadata change (90.915 seconds; exit 0). The earlier full-suite result is not represented as a second run after that final metadata-only adjustment.

Local reproduction uses the retained original ignored runtime Planner response at runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json through the unchanged M2.2 ParcelBackend fixture, plus tracked source/plan/candidate evidence. That historical file is not regenerated, edited or staged; a checkout without it cannot rerun the ParcelProof fixtures until the original evidence is supplied.
