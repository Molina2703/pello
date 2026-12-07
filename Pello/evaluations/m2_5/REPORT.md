# M2.5 Runtime Sandbox Feasibility Witness

## Verdict: EXPERIMENT_BLOCKED

The installed local app-server responded to initialize and
windowsSandbox/readiness. It reported runtime 0.163.0 and updateRequired with an
initially empty temporary CODEX_HOME. Frozen readiness gate stopped execution.
No command/exec, untrusted Python, access-denial or isolation capability was
demonstrated. This result does not establish that the configured user's sandbox
is unavailable, requires upgrading, or is insufficient.

## Starting state and gate

Git root is the project parent; source working directory Pello/.
Branch codex/pello-phase3c; starting/final HEAD
8a2103108f2884524f013a2ab05a7484d2ffe2c4. Initial tracked state clean;
pre-existing untracked/ignored evidence preserved. Initial gate GO_LIMITED,
subject to no setup/ACL/config/credential changes. M2.3 committed implementation
and evaluation present; M2.4 is the preceding conversation audit, not a local
evaluations/m2_4 directory.

Installed openai-codex/openai-codex-cli-bin 0.163.0; pydantic 2.14.1.
Exact command interface identified statically: CodexClient.request(command/exec)
with CommandExecParams and CommandExecResponse. Typed policy supports
workspaceWrite/readOnly; typed permissionProfile absent. No model turn required.
Actually exercised only initialize + readiness. No schema declaration is treated
as runtime sandbox enforcement.

## Experiment and results

Parent created dedicated disposable root, scratch and empty runtime home outside
repository. It copied no authentication/global configuration/sandbox credentials.
Only per-process safe configuration was used. No real database or credential
was a probe target. SDK emitted helper PATH-alias refusal for TEMP home; cause
of readiness result not established. No setupStart, elevation request or fallback.

S1-S10 all BLOCKED before command execution; see TEST_RESULTS.md. Trusted dummy
files/database/secret and network listener were not created. Therefore there is
no synthetic parent-observed denial/hash/SQLite witness to report. Existing
repository preservation is a separate observation, not proof of sandbox denial.
Parent identity MOLINA\USUARIO; no sandbox process identity/token observed.

Acceptance ledger: 6 PASS static/preservation items, 10 BLOCKED. Test runner:
Final 18 cases, 8 passed (including hash and finalizer guard), 10 blocked skips,
exit 0, .067s unittest/.688s wall. Initial 17-case result retained separately.
SDK diagnostic exit 0 means captured blocked result, not acceptance.
No broader suite rerun; no production modifications needed regression execution.

## Integration and authenticity

EXECUTION_PATH_AUDIT.md covers pipeline, verification_worker, supervised, legacy
supervisor/start/resume, codex_worker/engines, constrained sdk_smoke, installation
and separate Node QA expression route. Owner-level candidate verification remains
unchanged. Whether all paths can migrate safely without extra infrastructure is
NOT_VERIFIED; structurally plausible adapters are not demonstrated integration.

Parent-observed exit code cannot authenticate tests a candidate can manipulate;
candidate JSON/stdout are untrusted. Parent fixture hashes would establish actual
bytes, not semantic correctness or Reviewer authorization. Current same-owner
Core/test/evidence authority and production-ingestion gap remain as in M2.4.

## Integrity and checkpoint

4,926 pre-existing files checked: no byte/mtime change, deletion, read error or
unexpected addition outside evaluations/m2_5. Production/M2.3/test/database
hashes retained. Sampled source/project/DB/config ACLs and config bytes unchanged.
Git branch/HEAD unchanged, tracked diff empty. No push/merge/commit; blocked
result does not satisfy checkpoint conditions. New evidence remains untracked.
Environment directories .git/.venv/.setup-repro/node_modules excluded from byte
inventory; no claim of exhaustive system-wide permission/network monitoring.

## Next smallest step

Review a credential-free non-temporary runtime-home fixture or safe existing
readiness metadata reference, preserving this original blocked record. Establish
readiness without modifying users/ACLs/global config; if impossible, document
exact setup authorization needed. Only then freeze a revised experiment and
exercise S1-S10. No SDK migration/new infrastructure is justified by this result.
Production scope ingestion and all existing M2.3 boundaries remain unchanged.

All required documents, protected expectations, executable readiness witness,
sanitized runtime JSON, test logs and integrity/hash manifests are retained here.
