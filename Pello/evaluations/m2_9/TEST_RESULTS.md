# Test results

All new runtime invocations followed exact-source independent static GO; each integration correction received a renewed GO before a fresh root. Working directory Pello; existing .venv/Scripts/python.exe -B; environment PYTHONPATH=tests;., PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1. Exact child commands/timings/exits in *_result.json.

| Run | Actual result | Time / exit |
|---|---|---|
| run_demo prepare first | FAIL; Core BLOCKED before planning; zero attempts/business tests; diagnostic empty-attempt IndexError also preserved | 4.209s tool wall, exit1 |
| run_demo prepare second | FAIL; same native initial-workspace guard, zero attempts/business tests | 4.511s tool wall, exit1 |
| run_demo prepare corrected | RUNNING/VERIFIED,16 actual business cases passed, pending independent review and no checkpoint | 8.452s tool wall, exit0 |
| run_demo resume after separate review | COMPLETE/APPROVED, actual Core commit, new-process equality | 4.713s tool wall, exit0 |
| run_checks acceptance | 10 grouped cases PASS,0 FAIL/ERROR/SKIPPED | 41.947s unittest /42.844s wall, exit0 |
| Separate Reviewer direct unittest | 10 grouped cases PASS,0 FAIL/ERROR/SKIPPED | 41.108s unittest, exit0 |
| run_checks focused | 137 PASS,0 FAIL/ERROR/SKIPPED | 207.645s unittest /209.625s wall, exit0, no timeout |
| run_checks full | 280 PASS,0 FAIL/ERROR/SKIPPED | 318.650s unittest /320.609s wall, exit0, no timeout |

Actual commands: `-m evaluations.m2_9.run_demo prepare`, then `resume`; `-m evaluations.m2_9.run_checks acceptance`, `focused`, `full`; separate `-m unittest evaluations.m2_9.test_acceptance -v`. Full invokes `-m unittest discover -s tests`, excluding evaluation folders covered separately. Wrapper timeout480s; native Core verifier bound30s; no completed run timed out. The demo verifier log records16 methods in3.524s. Its counts/source integrity are actual process-observed outputs. Worker exit0 is explicitly inferred from unchanged native passed logic; Core does not store the raw integer. The fixed known-failure fixture actually runs17 tests16pass/1fail, producing native failure and no review/checkpoint; the corresponding M2.9 case passes by asserting that failure is preserved.

Protected definitions were frozen before integration implementation and never altered: test_acceptance SHA8aaa4df406eddac2ee4a5a2bae353660e027b3fb2d39f5307e23fff15fef266d; wrapper780f76a874a0095e5d1c4096f5fe1f422f9cd88c9c2404de62c43f48d2e453cf; protected manifest3d3f9d8cfab42ba8cf8c66ded4d8d317a18dbd382a36dec62dd156bd80d84098. All original M2.8/M2.2/M2.3/M2.7 tests remain unchanged. Hash manifests/security gate bind exact files. Same-owner permissions are not OS-enforced protection.

Failed preparation logs, native reports and roots are preserved in prepare_initial* and prepare_second*. Native Git's initial file policy differed from later artifact policy; first byte restoration was insufficient. Final scoped process-local Git configuration creates the native initial baseline under the same policy as later byte-exact delivery. No Core guard, state/HEAD or expectation changed. The wrapper imported-class fixture issue was fixed by the Tester before freeze/execution, not by weakening a failing expectation. One non-runtime JSON evidence export needed explicit UTF-8 after a host-default decoding error; no test or Core result changed.

No unsafe/blocked case is counted PASS. Conditional symlink branches inherited from M2.8 are unmeasured; no runtime symlink/OS confinement proof is claimed despite aggregate skipped count0. Actual SDK calls, arbitrary generation/execution, live agency integration, accepted recovery and production review authenticity are outside this result. Independent fixture metadata and stdout/JSON are not authenticated against a hostile owner. Frozen tests, actual logs and exact Core source establish the bounded claim only.
