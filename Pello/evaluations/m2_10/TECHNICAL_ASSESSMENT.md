# M2.10 inspection and proposed contract

Status: proposal only; no production changes, new executable tests, runtime GO, or M2.10 validation. This document is an engineering assessment, not an independent Tester or Reviewer verdict.

## Repository and evidence

Inspected branch `codex/pello-phase3c`, HEAD `a5b9019780bb7900a8cd72caea1c9b422833d12a`, six commits ahead of its configured upstream. Existing untracked files were present at inspection and have not been removed or modified. M2.9 delivery commit `b33103ab8238bce83b8a1c36c5b5095fe1bff099` is not in this repository's object database; `git bundle verify evaluations/m2_9/delivery.bundle` succeeds and lists that commit as both bundled HEAD and master, with complete bundled history. The four M2.9 protected file SHA-256 values match `protected_hashes.json`.

The V1 specification is the target, not proof of implementation. M2.9 reports a fixed-artifact demonstration classified TESTED WITH MOCKS; its earlier test counts are historical results, not newly rerun here. Production scope ingestion remains disabled and unresolved C13 conditions remain unresolved.

## Current Core path and gap

* `PipelineManifest` validates declarative local Python/Git tool restrictions; `create_pipeline` rejects the isolated-offline scope mode, copies and hashes the suite, initializes a Git workspace and persists project/manifest/policy. It does not ingest a revocable local grant for verification.
* `pipeline_store.py` persists projects, attempts, exchanges, model operations and checkpoints in SQLite. Model operations have project and phase identity, while attempts identify project, task and attempt. These records are not a local authorization ledger. The separate n8n closeout authorization is resource-specific and is not an appropriate local grant or permission to access an external service.
* `run_pipeline` holds a per-project writer lock, checks suite integrity and workspace/Git checkpoint consistency on resume, schedules dependency-ready tasks, and dispatches the actual execution, verification, review and checkpoint steps. An interrupted verification without saved evidence is blocked; the Reviewer cannot override a failed test. The source snapshot and suite hash checks establish integrity against recorded state, not a current revocable authorization.
* `_verify_increment` checks suite integrity, then `_run_suite` invokes `verification_worker.py` in a child process for the current and already approved suites. No authorization generation or revocation is consulted at that point of use. `_finish_review` evaluates evidence; `_checkpoint` checks the source snapshot and suite integrity before Git delivery and marks the task approved. Neither checks a local grant. A separately written fixture refusing before Core invocation would not fix this.
* `planning_contracts` and `inspect_planned_manifest` explicitly report `execution_authorized=false` for their planning scope. That is not a revocable execution grant. Existing tool declarations, budget, STOP/recovery, offline-scope and external restrictions must remain effective.

## Narrow proposed contract

Scope only the real local verification operation for an explicitly selected bounded pipeline project. Do not authorize arbitrary executor output, SDK activity, external resources, or production issue-scope ingestion. The grant is additional to every existing gate. Existing projects retain their current semantics; they must not be described as receiving this new protection. A new protected project must require the grant and fail closed if it is missing or malformed.

For each verification attempt, bind a locally reviewed grant to: project ID; task ID and attempt number; a fixed operation kind identifying the exact Core verifier invocation and suite set; the post-materialization workspace snapshot; the existing protected-suite hash; and the current authorization generation. The operation kind fixes the local resources to the project's existing workspace, acceptance copy and evidence location, and the existing worker's bounded invocation; it is not an open-ended path or command grant. The identity of the reviewed fixed artifact is included in the workspace snapshot. Explicit suite-set identity matters because verification also reruns approved suites. Reuse existing hash algorithms and canonical representations, with unambiguous encoding.

Persist grant/revision/revocation and validation decisions in the existing SQLite database, with explicit grant issuance and revocation controlled by the local operator. A generation advances on replacement or revocation; old grants never become current on restart. No Reviewer PASS issues, reactivates or substitutes for a grant. The local grant is a controlled test input, not authenticated production authority or OS isolation.

Revalidate at the real worker invocation, on resume, and before approval/checkpoint progression. Stale revision, revocation, scope or artifact mismatch, missing grant, and changed protected tests must block before a new worker effect and prevent an unauthorized later checkpoint. Check each actual suite invocation or bind and validate the entire exact suite set in a way that cannot omit a rerun. Previously emitted checkpoints must not be erased; a failure must not produce a new checkpoint for the unauthorized attempt.

The existing project lock can serialize cooperating pipeline operations and a grant/revocation API if that API also holds the lock. Revocation becomes effective when its serialized update commits; an already-running child cannot be retroactively stopped by this contract. A process with direct same-owner filesystem or SQLite write access, or a race outside the cooperative lock, is outside this guarantee. Exact lock/recovery behavior and crash handling must be reviewed before implementation; SQLite validation and a later child process launch cannot by themselves establish atomicity against an uncooperative writer.

## Proposed source changes requiring prior explicit approval

1. `athis_autopilot/pipeline_store.py`: additive SQLite persistence and narrowly scoped grant/revision/revocation/decision access using the existing database and project lock; preserve existing operation tables and budgets.
2. `athis_autopilot/pipeline.py`: require and revalidate the grant at actual verification and before review/checkpoint progression for the selected protected project, including normal resume and negative state handling. Preserve existing verifier, pipeline and recovery logic.
3. `athis_autopilot/pipeline_contracts.py`: only if necessary to mark a project as requiring this contract with a backwards-compatible, explicit opt-in; the precise interface should be fixed with the independent acceptance contract before coding.

An additive opt-in protects only the selected new path; it must not be represented as a global authorization retrofit. No authorization database, second pipeline, external access, generated-code execution permission, or change to historical protected tests is proposed. Final exact interfaces and migration details remain subject to the protected tests and safety review.

## Acceptance cases to freeze before implementation

An independent Tester must turn these into executable protected definitions, record hashes before any implementation, and retain control of any justified correction. Exercise `create_pipeline` and `run_pipeline` with disposable local fixtures and the real worker, not a pre-Core filter. Cases: valid exact grant; missing grant; effective revocation; stale generation; altered reviewed source; altered protected tests; different task, attempt, operation or suite scope; fresh-process resume after invalidation; positive review unable to bypass invalidation; dependent increment with fresh grant; same dependent increment with stale grant; and no new unauthorized approval/checkpoint or fabricated records on failure. Record actual subprocess results separately from native SQLite and review conclusions.

The dependent increment must observe and depend on the verified A artifact through normal pipeline state and the actual selected verifier operation. The exact deterministic fixture is still to be designed; merely declaring a dependency is insufficient. Frozen candidate code and every executable entry point require separate static safety review and explicit runtime GO before any execution. A modified executable candidate needs a renewed review and GO for the changed scope. No tests or demonstrations have been executed for M2.10.
