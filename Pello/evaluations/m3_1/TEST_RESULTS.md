# M3.1 actual offline verification

Existing `.venv/Scripts/python.exe -B` from Pello; `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`, `PYTHONPATH=tests;.`. Environment and disposable CODEX_HOME/Git support paths are recorded in ENVIRONMENT.json. User/global SDK and Git configuration were not edited. Separate static GO preceded every candidate import/test execution. No executable correction or protected-test correction was needed in any run.

| Run | Actual result | unittest / outer wall | Exit / timeout bound |
| --- | --- | --- | --- |
| New protected acceptance |21 PASS,0 failures/errors/skips |11.727s /13.8962234s |0 /120s, no timeout |
| Existing planning/recovery |58 PASS,0 failures/errors/skips |27.735s /29.4006461s |0 /300s, no timeout |
| Historical lineage/scope |28 PASS,0 failures/errors/skips |28.845s /30.3637811s |0 /360s, no timeout |
| Full existing discovery including new tests |301 PASS,0 failures/errors/skips |289.414s /291.5152989s |0 /600s, no timeout |

Exact argument arrays, start/end timestamps, actual exit and wall duration are in each run's result.json, with unchanged stdout.log/stderr.log beside it: acceptance/, planning_recovery/, historical_safeguards/, full_suite/. The planning/recovery and historical runs used separate processes concurrently; counts overlap the full suite and must not be summed as distinct coverage. Full unittest discovery excludes evaluations/, which the required historical command covers separately.

The schema tests use independently supplied synthetic responses and local Core persistence; they are not provider efficacy results. Legacy/new history rows seeded inside tests are explicit synthetic unit inputs, not manufactured production or Trial01 event history. Known-invalid schema/provenance controls pass by observing required rejection, not by relabeling unsafe behavior as approved. Existing regression subprocesses execute fixed trusted fixture code, not model-generated business output. No live SDK/catalog/credential/provider call was made.

Historical scope tests used the retained ignored original understand response at runtime/phase3c/projects/phase3c3-heldout-i/evidence/version-1/understand/codex_result.json, hash recorded in ENVIRONMENT.json. That evidence was read, not regenerated. Test case counts do not establish arbitrary-code isolation, authenticated Reviewer ingestion, positive recovery or complete C13 compliance. Protection is logical Tester responsibility plus integrity hashing, not an OS write boundary.
