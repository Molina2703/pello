# Candidate execution paths: static audit, unchanged

References relative to repository project root; locations reflect starting HEAD.
The current runtime witness executed no candidate code and proves no migration.

| Path | Candidate reach and process | Authority / results | Future integration assessment |
|---|---|---|---|
| athis_autopilot/pipeline.py:252-276 | _run_suite launches verification_worker with ordinary Popen | Owner token inherited; env filtering/-I/timeout are not OS isolation. Parent reads exit/log/JSON; JSON made inside candidate-sharing interpreter | command/exec is a possible replacement boundary, unverified here |
| verification_worker.py:61-100 | unittest discovery/import executes generated workspace code in verifier | Copies avoid bytecode/links and hashes detect changes, but generated code shares interpreter with counts/report writer; host files remain reachable under owner authority | Confining whole process would protect filesystem, not authenticate in-process test results |
| supervised.py:188-225 | _verify launches same worker with Popen | Same owner exposure and candidate-produced results | Same potential adapter; must cover resume |
| supervisor.py:169-195 | verify invokes unittest subprocess with workspace/PYTHONPATH | Owner-level arbitrary candidate import; hash check is not independent enforcement | Legacy path must be constrained or unavailable in any claimed safe mode |
| supervisor.py:255-270 / cli.py:242-255 | Legacy start/resume invokes run_codex with no role | Worker still selects workspaceWrite, but skips modern restricted_overrides and supplied-context controls | No safety claim may omit legacy restart routes |
| codex_worker.py:94-215 | Trusted host SDK wrapper creates/resumes role threads; executor can use shell | Wrapper itself is owner, model tools intended sandboxed. Reviewer/planner/tester tool surfaces disabled. Session/output files and SQLite host writes remain trusted-owner work | Keep wrapper outside candidate process; independently validate policy and correlated output |
| engines.py:35-81,147-212 | Trusted wrapper Popen/shared SDK worker | Popen alone is not candidate execution; candidate commands occur through runtime or later verification | Do not mistake shared worker or different thread ID for OS authority |
| sdk_smoke.py:22-36,65-75 | Generated module imported by owner verifier | Exact AST equality to fixed benign add(a,b) checked before import; not unrestricted candidate route under unchanged validator | Installer diagnostic, separate from general verifier; no blanket unsafe-code claim |
| installation.py:75-99 | Runs repository unittest/install checks as owner | Trusted repository tests, not normal product dispatcher; can invoke test fixtures | Do not use installation suite to probe arbitrary candidates |
| n8n_qa.py:78-96 | Blueprint-controlled expressions evaluated in Node vm in ordinary subprocess | Separate generated-JS route; timeout/vm context not independently enforced OS boundary | Any future whole-system claim must account for this route; not exercised here |

SQLite connections: supervisor.py:33-60, bridge.py:9-48 and
product_planning.py:597-643 use ordinary host sqlite3 and initialize tables.
No Core constructors were called in this experiment. No real database was opened.

Core/checkpoint recovery and SQLite reconstruction do not change OS identity.
Owner-level verifier paths remain reachable after restart and remain unchanged.
Trusted code/state/test/evidence directories are owner-writable in the observed
M2.4 architecture; the current audit does not perform attack writes against them.

Local process adaptation appears structurally plausible for the Python verifier
without rewriting planning or SQLite. No current runtime evidence proves the
required confidentiality, subprocess, path or network boundary, so migration of
all paths without additional infrastructure is NOT_VERIFIED.

Authenticity: parent-observed exit status is stronger than an arbitrary JSON
claim, but candidate can intentionally exit zero. Parent hashes establish actual
fixture bytes only. Candidate stdout/report cannot authenticate Reviewer decisions
or objective test success. Test expectations must live outside candidate writes;
same-interpreter result tampering remains a separate limitation even if sandboxed.

Search used: rg -n 'subprocess\.(Popen|run|call|check_output)|exec\(|eval\(|runpy|import_module|TestLoader|discover\(' athis_autopilot
