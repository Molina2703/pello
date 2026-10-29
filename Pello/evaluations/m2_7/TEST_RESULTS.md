# Test results

Protected acceptance was authored by a separate Tester and hashed before fixture.py existed. test_acceptance.py SHA-256 cf4692fd8e2ede7cb2806bc31deec808b8fda5a8b1a248075d08d1e17ec5e9f1. All protected hashes match; no expectation or historical test was changed. Hashes are in protected_hashes.json and integrity.json. Shared owner permissions do not provide OS test protection.

Environment from Pello: PYTHONPATH=tests;., PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1 (runner sets these). Commands:

- `.venv/Scripts/python.exe -B -m unittest evaluations.m2_7.test_acceptance`: final 7 PASS, 0 FAIL/ERROR/SKIPPED, 17.707s, exit 0; acceptance.log.
- `.venv/Scripts/python.exe -B -m evaluations.m2_7.run_checks targeted --timeout 240`: 136 PASS, 0 FAIL/ERROR/SKIPPED; 76.062s unittest / 77.703s wall; exit 0; no timeout. Exact module command in targeted_result.json. Includes affected architecture, increment, contract, diagnostics, assembly, recovery/approval and M2.2/M2.3 lineage/scope/security/persistence. Generalization uses unrelated M2.3 synthetic case; source_related, missing/stale/forged/replayed/wrong bindings, marker stripping/provenance and conflicting decisions remain rejected.
- `.venv/Scripts/python.exe -B -m evaluations.m2_7.run_trace`: exit 0, fresh process equality, schema unchanged, only W05 narrow issue hit removed; trace.json. Command timeout 60s on fresh process; no timeout occurred.
- `.venv/Scripts/python.exe -B evaluations/m2_6/baseline_trace.py`: exit 0; historical baseline unchanged; output m26_regression.json, no M2.6 file rewritten.
- Independent technical Reviewer: 13 PASS, 0 FAIL/ERROR/SKIPPED, 22.801s, exit 0; exact command in TECHNICAL_REVIEW.md.

Historical first M2.7 run: 7 tests, 4 PASS and 3 ERROR, 0 FAIL/SKIPPED, 16.123s; FAILED(errors=3). The added W08 explanation exceeded the existing 6000-character assembled specification bound. The newly added explanation was shortened; no production limits or protected expectations changed. Original log acceptance_initial.log retained. The initial pipeline invocation did not capture its process exit in a structured record; unittest reports FAILED, so no exact shell exit claimed for that invocation. A direct diagnostic single-test rerun reproduced the same error before correction.

Ignored historical fixture dependency: runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json. No generated customer implementation code or live SDK/agency operations. Full suite result is recorded separately below after completion. Green planning tests are not complete commercial acceptance or product delivery.

Full repository regression: `.venv/Scripts/python.exe -B -m evaluations.m2_7.run_checks full --timeout 420`, actual child `.venv/Scripts/python.exe -B -m unittest discover -s tests`. 280 PASS, 0 FAIL, 0 ERROR, 0 SKIPPED, 311.680s unittest / 313.843s wall, exit 0, no timeout. full_result.json and full.log preserve exact command/result. This discovery excludes evaluation folders, which were covered separately by the 136-test focused run. No BLOCKED mandatory checks remain within the controlled offline acceptance; production trust/confinement and actual W04/W05 business completion remain unverified.
