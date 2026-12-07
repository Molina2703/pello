# Observed local runtime evidence

One local app-server process, no inference/model/account calls or command launch.
Entrypoints exercised: CodexClient.initialize(), then
CodexClient.request('windowsSandbox/readiness', None,
response_model=WindowsSandboxReadinessResponse).

Installed SDK/CLI and reported runtime: 0.163.0. Pydantic: 2.14.1.
Readiness response: {"status":"updateRequired"}; elapsed 3.031 seconds
inside harness. Harness process exit 0 means diagnostic captured, NOT acceptance.

Per-process overrides: approval_policy="never", windows.sandbox="elevated",
web_search="disabled", features.apps=false, features.plugins=false,
features.multi_agent=false, shell_environment_policy.inherit="none".
No global config was copied/changed. Runtime cwd $FIXTURE/scratch;
CODEX_HOME $FIXTURE/runtime-home, initially empty. OS launch variables retained,
business/application environment variables omitted. No authentication copied.

stderr also warned that helper PATH aliases were refused because CODEX_HOME
was under an OS temporary directory. This warning is an observation, not proof
of why readiness was updateRequired. The configured user's real runtime home
was not tested. It is incorrect to infer that the machine/runtime requires an
upgrade or that command/exec confinement failed from this temporary-home result.

No command/exec request or sandbox policy was exercised. Planned policy only:
workspaceWrite, networkAccess=false, explicit scratch writableRoots, excluded
TEMP writes. No request for full access/external sandbox, no fallback, no setup.
Typed command schema has sandboxPolicy but lacks permissionProfile. Generic
request transport exists; no raw undocumented profile argument was tried.

The parent is the ordinary Windows owner; no sandboxed process identity exists
to report. SDK server was an ordinary child launched by the trusted SDK client;
it is not the proposed candidate boundary. No runtime/OS access denial occurred.
The only stop was application-enforced protected readiness gating.

No trusted dummy files, SQLite or secret were created because STOP preceded
fixture probes. Therefore target existence/readability, read denial, database
integrity, child confinement, paths/links, restart and network are unobserved.
Do not confuse preservation of existing files with a synthetic denial witness.

Sanitized structured evidence: runtime_evidence.json. Raw transient diagnostic
remains outside repository in the dedicated disposable directory. No marker or
credential value is retained. One post-run correction sanitizes nested escaped
Windows paths in logs; protected expectations and observed outcome unchanged.
