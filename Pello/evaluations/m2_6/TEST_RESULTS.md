# Test results

From Pello, PowerShell: `$env:PYTHONPATH='tests;.'; $env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'; .\.venv\Scripts\python.exe -B -m unittest -v evaluations.m2_3.test_scope_acceptance evaluations.m2_3.test_security evaluations.m2_2.test_parcel_persistence`.

17 PASS, 0 FAIL, 0 ERROR, 0 SKIPPED; 13.277s unittest duration, exit 0, no timeout. Log: test_output.log. Tests cover M2.3 conservative and source_related rejection, binding and tampering, cross-target/project replay, parent hits, unrelated synthetic example, assembly and manifest inspection exercised by existing tests, offline execution, production persistence, and M2.2 temporary SQLite fresh-process reconstruction. These are M2.3 general adversarial checks, not a complete new R32-specific adversarial suite. Test fixture uses ignored runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json.

M2.6 valid W05 decision, eligibility transition and independent reviewer verification: BLOCKED (not tested). Complete repository discovery: NOT RUN due to preimplementation gate stop; no claim of a current full-suite PASS. Historical M2.3 recorded 280 PASS before its final metadata-only change; details and historical corrected import errors in ../m2_3/TEST_RESULTS.md. No errors or corrections in this increment. Protected test SHA-256 recorded before run in protected_hashes.json; compare with Get-FileHash. No protected definitions changed.

