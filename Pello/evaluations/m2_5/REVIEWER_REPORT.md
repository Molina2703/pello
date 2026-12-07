# Independent technical review

Reviewer: separate m25_reviewer reasoning context, read-only inspection. It
witnessed protected hashes before implementation, inspected the SDK/source and
runtime/evaluation evidence, and performed no edits, tests, model/runtime calls,
permission probes or business operations. Shared owner filesystem means this
is procedural independence, not a separately enforced OS authority. No claim
of a verified independent production Reviewer identity/model configuration.

Findings reported independently:

1. Installed readiness API is distinct from mutating setupStart; setup must not
   be invoked. Native historical CLI probes do not verify command/exec behavior.
2. workspaceWrite ordinarily constrains writes, not arbitrary reads. S5 and
   child read expectations must FAIL if a later actual probe reads the dummy.
3. Current result observes initialize/readiness only: no sandbox enablement,
   runtime/OS denial, candidate process, child, path, network, restart or failure
   test. No missing target can be mistaken for a successful denial because
   all such scenarios are explicitly BLOCKED.
4. updateRequired concerns a deliberately empty temporary CODEX_HOME; the
   configured user's existing setup is untested. Helper alias refusal is not
   proved to cause this response. Do not infer a machine upgrade is needed.
5. A diagnostic sanitization defect retained nested escaped machine paths;
   fixed in retained evidence/future output only, without changing expectations.
6. Popen of trusted SDK wrapper is not itself arbitrary candidate execution.
   General verification imports are owner-level; smoke execution has exact AST
   restriction; Node expression route and legacy resumes must also be recorded.
7. Candidate stdout/JSON/zero exit are not authenticated acceptance or review.
8. No production paths were changed; no whole-pipeline isolation claim follows.
9. Under frozen STOP contract, EXPERIMENT_BLOCKED is defensible. Do not silently
   switch runtime home, copy credentials or initialize users/ACLs to continue.

Protected witnesses: all three digests in protected_hashes.json matched before
implementation. No correction to protected definitions occurred.

No validation-success checkpoint is justified by a blocked experiment.
Final parent integrity verification and ledger were supplied to the Reviewer.
It independently supported EXPERIMENT_BLOCKED and accurate preservation reporting,
with no validation-success checkpoint. It identified a reproducibility weakness:
the finalizer must reject future ready/different/called evidence rather than
rewrite it into the current blocked outcome. Fail-closed guards were added,
including Git drift in integrity failure; a separate negative regression passed.
Final test count is 18: eight pass, ten blocked skips. No second runtime run.
