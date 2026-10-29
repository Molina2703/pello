# Actual functional trace

Commands: .venv/Scripts/python.exe -B -m evaluations.m2_9.run_demo prepare, followed only after separate review by the same command with resume. Existing Core create_pipeline/run_pipeline ran without subclasses or patched methods. All process/SQLite/Git evidence is newly produced, not reused historical logs.

| Observation | Actual evidence |
|---|---|
| Register fixed artifact | Native project/manifest/policy in pre_review_core.json, source/test pins in receipt, initial real Git checkpoint |
| Materialize | Native before/after snapshot shows exactly component and ARTIFACT.json added; original component SHA256 1eac086639cb820f19734262b0dcb804810a44e14317ac5cf6ea726a93ab0ebb |
| Verify | Actual verification_worker.py -I invocation in native suite reproduction; core_tests.json =16 executed/16 passed/0 failed/0 skipped; materialized_integrity and source_integrity true |
| Review handoff | Actual project RUNNING, attempt VERIFIED, review operation IN_FLIGHT/response NULL, no checkpoint; prepare.log exit0; passed=false |
| Separate review | Actual request SHA b8378cd7cdd7f9be1b9f50f3d1dcbd277072bae66604f4679b5721179d600b1e; independently authored local response SHA f7b7569acbfe78e53a491d7cbb41461b7ed1da0cd92c35e8576c8509d0088f14 |
| Normal resume | Native completed review operation, review exchange PASS, Core checkpoint COMMITTED, task/attempt APPROVED, project COMPLETE |
| Real delivery | Core Git commit b33103ab8238bce83b8a1c36c5b5095fe1bff099 contains byte-identical business component and receipt; delivery.bundle verifies complete Git history |
| Reconstruction | New trusted Python process mode=ro returns identical native records, exit0; final digest in persistence_evidence.json |

Actual business scenarios run inside Core's unchanged 16 tests: synthetic recording; UNKNOWN/TIMEOUT; persisted linked evidence; unresolved-repeat refusal without another operation; fresh-process reconstruction; duplicates no-op; conflicting observations rejected; unvalidated notes preserve UNKNOWN; SQLite ABORT rolls back. Parent cases execute the delivered clean-workspace component; unchanged child probe executes the pinned protected duplicate. No external retry/submission occurs.

Actual negative M2.9 acceptance demonstrates 17 tests with16 pass/1 genuine protected failure -> native FAILED/BLOCKED, no Reviewer or checkpoint. Missing Reviewer response resumes to BLOCKED without another backend call. Disposable source drift and protected test corruption block without executing changed code. These are expected failure-path observations, not 17 passing business tests.

Intermediate flow-state list in delivery_trace.json is explicitly inferred from actual Core control flow plus pre/post records, not a native chronological event log. Successful worker exit0 is inferred from the unchanged Core passed predicate; literal native returncode is not persisted. Unittest log/counts, outer exits, source snapshots and native SQLite records are actual. Two preparation failures remain preserved as BLOCKED with zero attempts/business tests; no state reset or guard bypass was used.

Core classification remains TESTED WITH MOCKS because Planner/Coder adapters are deterministic. The source was already implemented before this run. No SDK generation/correction, authenticated Reviewer, C13/W05 completion, arbitrary-code confinement or full product delivery is claimed.
