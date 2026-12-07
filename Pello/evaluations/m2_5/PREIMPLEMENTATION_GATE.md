# M2.5 preimplementation gate: GO_LIMITED

Verified branch codex/pello-phase3c; HEAD
8a2103108f2884524f013a2ab05a7484d2ffe2c4. Actual Git root is the project
directory's parent. Tracked worktree clean; pre-existing untracked/ignored
evidence preserved in an external 4,926-file SHA-256 baseline.

M2.3 implementation and committed evaluation evidence are identifiable.
M2.4 is the preceding read-only audit response in this conversation; no
evaluations/m2_4 directory exists. Its hypothesis is not runtime validation.

Installed openai-codex and openai-codex-cli-bin are 0.163.0; pydantic 2.14.1.
Inspected generated/v2_all.py CommandExecParams/CommandExecResponse,
WindowsSandboxReadinessResponse, SandboxPolicy and client.py request/start.
Exact entrypoint: CodexClient.request('command/exec', params,
response_model=CommandExecResponse). No thread or live model turn is required.
Policy variants include readOnly, workspaceWrite, dangerFullAccess and
externalSandbox; only workspaceWrite is authorized for successful probes.
The typed command schema lacks permissionProfile. No newer API is assumed.

Read-only windowsSandbox/readiness is allowed. setupStart is forbidden.
The first runtime uses a new empty disposable CODEX_HOME, no copied auth,
sandbox credentials, configuration or project instruction files. It uses only
per-process overrides. If readiness is not ready, STOP before command launches;
do not copy secrets, initialize sandbox users/ACLs, or fall back to another tool.
This may limit what can be established about the installed user's existing setup.

All targets and writable output reside in a newly created OS temporary directory,
outside the repository. The trusted parent retains evidence/expectations outside
the sandbox writable workspace. Logs copied into evaluations/m2_5 are sanitized.
No real state or credential is a probe target; no external network target.

Known owner execution routes before implementation: pipeline._run_suite and
supervised._verify -> verification_worker (generated imports); legacy
supervisor.verify -> unittest; sdk_smoke -> AST-constrained generated module.
installation runs repository tests; n8n_qa runs generated JS expressions and
is recorded separately. SDK wrapper Popen itself executes trusted wrapper code.
No route is changed here.

Protected contract, plan and acceptance definitions were hashed before harness
implementation. Separate m25_reviewer context independently witnessed all three
hashes. Shared owner filesystem is not an independent OS authority.

Commands: git rev-parse --show-toplevel; git rev-parse HEAD;
git status --short --branch; rg execution APIs and subprocess/import call sites;
standard-library importlib.metadata; read SDK source; SHA-256 baseline with -B.
