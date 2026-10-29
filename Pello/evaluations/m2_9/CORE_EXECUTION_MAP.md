# Actual Core execution map

| Responsibility | Actual source/interface | Operational boundary |
|---|---|---|
| Analysis and planning | product_planning.ProductPlanningCore.planner_input; planning_contracts validators | Conservative blockers; offline scope remains non-executable |
| Registration | pipeline.IncrementalPipeline.create_pipeline | Validates manifest/tools/suites, rejects execution_mode, stores project/manifest/policy, hashes acceptance, initial Git commit |
| Planner | _plan_pipeline -> _call -> supervised.SupervisedCycle._turn | Native plan schema and persistence; M2.9 uses declared fixed data, no live model |
| Materialization | _execute_increment -> executor backend | Core observes snapshots and allowed components; copies fixed existing bytes only |
| Tester | _verify_increment -> _run_suite -> verification_worker.main | Real Python -I subprocess, fresh source copies, unittest counts, integrity checks, 30-second bound, native exchange |
| Reviewer | _finish_review -> _call/reviewer | Actual source/diff/counts context; PASS cannot override tests; local separate reasoning is not production authentication |
| Persistence | pipeline_store.PipelineStore; bridge.Bridge; supervisor.Supervisor.db | Existing SQLite projects/tasks/attempts/exchanges/operations/sessions/checkpoints; no migration |
| Resume | run_pipeline, _check_checkpoint, _verify_increment, _turn | Missing uncertain results block; saved-result replay; interrupted verifier without evidence cannot blindly rerun |
| Checkpoint | _checkpoint -> _git | PREPARED record, real Git commit and source comparison, COMMITTED/task APPROVED |
| Permissions | PipelineManifest guards, PipelinePolicy, reserve, project_lock | Offline create/resume, budget and single-writer rules unchanged |

Legacy Supervisor.verify/run and SupervisedCycle.run_supervised are operational alternatives, not used to build a second pipeline. Existing SDKBackend/codex_worker calls are deliberately not invoked. A logical role name is not proof of authenticated independence. Synthetic adapter thread IDs/capabilities are fixture routing metadata only; Core's TESTED WITH MOCKS classification is retained. Model authentication/readiness and arbitrary-code confinement remain unresolved.
