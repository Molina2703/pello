# M2.3 test results

Fixed expectations and executable acceptance were hashed before production edits and witnessed by the independent technical Reviewer. `acceptance_hashes.json` records the baseline, controlled correction and final hashes. The only protected test correction repaired the synthetic helper's incorrect source anchor and broad-parent wording after independent confirmation; no assertion was weakened. Same-owner filesystem access prevents OS-enforced isolation; witnessed hashes detect changes but are not a trusted production sandbox.

## Final focused verification

Command: `.venv/Scripts/python.exe -B -m evaluations.m2_3.run_checks targeted --timeout 240`. The runner records the full unittest argument list in `targeted_result.json`; environment sets `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`, and PYTHONPATH to the repository tests directory plus project root so existing bare test-module imports resolve. Final result: **129 PASS, 0 FAIL, 0 ERROR, 0 SKIPPED**, unittest duration 51.891 seconds, wall 53.219 seconds, exit 0. The set includes 16 M2.3 acceptance/security tests, M2.2 normalization/persistence compatibility, M2.1 relevant regressions, architecture/increment/contract/input/schema/context/approval/recovery and diagnostics tests.

| Acceptance group | Expected and actual evidence | Status |
|---|---|---|
| A/B | No decision remains M2.2-blocked; ordinary JSON/fake context, missing/invalid/untrusted reviews release nothing or reject. | PASS offline |
| C/D/E | Exact local DOES_NOT_APPLY removes only reviewed hit; each W01/W02/W03 prerequisite blocks until complete. Architecture/increments/contracts/manifest/diagnostics/assembly report W04 ready with synthetic prerequisites complete. | PASS offline |
| F/G/H | W06 retains original P-7 blocker; W05 retains R32; W07/W08 retain agency, resources, authorization, dependencies and recovery gates. | PASS |
| I | Unknown origins, matching Planner/Coder witnesses, missing/changed evidence, analysis/node/IDs/citations/lineage/markers, unsupported/bool/float/string versions, duplicates/conflicts/wildcards/digests, stale revision and cross-target/project replay reject; APPLIES/UNCERTAIN release nothing. Parent+derived hit remains blocked and source_related refuses exemption. | PASS |
| J | Real normalizer and Core SQLite writes, existing operations records, explicit controlled harness witness, fresh process and revalidation produce identical assembly digests. Missing or changed registration/provenance/state rejects. | PASS offline |
| K | Unrelated LOCAL refusal waits for INTAKE then becomes planning-ready; conditional VENDOR remains issue/authorization blocked. Independent semantic review covers the target distinction. | PASS for target scope |
| L | execution_authorized remains false; customer approval flag changes invalidate binding; offline manifest creation and resume are refused; production persist/reconstruct stays conservative even with stored offline reviews. | PASS |
| M | R18 A–B/C–D claims, original R19/R26/R32, issues, citations, eight nodes and dependencies preserved; input analysis unchanged. | PASS |

A final metadata-only change adds explicit offline labels to standalone manifest inspection. After that change, the 51-test M2.3/pipeline/worker/diagnostic set passed in 90.915 seconds, exit 0; see final_metadata.log and final_metadata_result.json. The full 280-test run preceded this metadata-only change. All negative security tests passed. Their rejection is atomic, not an explanation converting a failing test to PASS. Supported offline reconstruction catches saved-result marker stripping; arbitrary owner-authored marker-free executable artifacts are outside the claimed trust boundary.

## Earlier observed failures and correction

The first acceptance run exposed a production read-only connection not being closed (Windows temporary database cleanup error) and an incorrectly anchored synthetic fixture. The connection now closes via contextlib.closing; the independently approved fixture correction has a new witnessed hash. Reruns pass. The first broad module invocation had one unittest loader error in existing test_planning_context_budget because it imports test_product_planning without a package prefix. `initial_import_error_targeted.log` and its result preserve that failed command (exit 1). The same convention caused two loader errors in the first direct pipeline metadata invocation (preserved in initial_metadata_import_error.log). Adding the tests directory to the runner's PYTHONPATH fixed invocation only; existing tests were not edited. Final broad result above replaces neither historical log nor protected expectations.

## Persistence, trace and context commands

- `python -B -m evaluations.m2_3.run_experiment`: exact six-scenario trace, actual temporary SQLite and fresh-process equality, no new tables, manipulated request rejection. Exit 0.
- `python -B -m evaluations.m2_3.measure_context`: legacy 45,737 prompt chars; mixed 53,714; both fit 55,000. All-marked homogeneous control is invalid under v1, measured only diagnostically. Exit 0.
- Independent Reviewer executions: 16 M2.3 tests passed (10.295 seconds), 62 relevant M2.2/graph/contract/persistence/diagnostic tests passed (17.637 seconds), both exit 0.

Full discovery: `.venv/Scripts/python.exe -B -m unittest discover -s tests`, **280 PASS, 0 FAIL, 0 ERROR, 0 SKIPPED**, 275.189 seconds unittest / 277.141 seconds wall, exit 0, completed within the 300-second bound. Exact command and outcome are in `full_result.json`/`full.log`. Production trusted review integration, live SDK schema acceptance and full OS protection are not verified or enabled.

The local core.autocrlf setting is true. Package-local .gitattributes disables newline conversion for the three witnessed acceptance/helper files so the recorded byte hashes survive checkout, and retains raw console-log bytes (reviewed directly rather than as text patches). Existing acceptance contents remain unchanged.

Final independent post-metadata check: 49 acceptance/security/pipeline/diagnostic tests passed in 95.061 seconds, exit 0. The independent staged review also verified that no historical artifacts or existing protected tests were staged.
