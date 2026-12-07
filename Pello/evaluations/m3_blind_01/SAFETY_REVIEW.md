# Independent static safety review — M3 Blind Trial 01

Reviewer responsibility: `/root/static_safety`, separate from business author, rubric Tester and trial-driver author. Review date: 2026-11-01. **GO_STATIC_FOR_FROZEN_PLANNING_ONLY_CANDIDATE**, conditional on matching the final manifest and explicit operator runtime approval. This verdict authorizes no execution by itself. No candidate import, compilation, test, native sandbox probe, SDK/account call or trial execution was performed during this review. Runtime feasibility, model availability, blindness and M3 success remain unobserved.

## Exact executable identities reviewed

SHA-256 of current file bytes:

| File | SHA-256 |
| --- | --- |
| `run_trial.py` | `5f1e9bfdafb969629d471bd5e5400f4f74db913fa53d4dee276b4acc7bcd2adb` |
| `reconstruct.py` | `4a99425d2a1a4f62d2a5b167260ab4f3968c86c5a5e4e02882a4d3790fc40408` |
| `athis_autopilot/product_planning.py` | `02e4da268ce779e5d36d8fff2e4821c0dcf9fa893ba18927ec58bddca52aa709` |
| `athis_autopilot/ai_supervisor.py` | `5564cae7876f6361a51d81bd9083523105857b88c770f2b6393b2a59647ae811` |
| `athis_autopilot/codex_worker.py` | `d75dee44f1ccc9a2b19865e200fa68f0f54d1f506e5894136a692809af5cd6b0` |
| `athis_autopilot/engines.py` | `d68c95b53f9d39cc7cb4454fd026c700f95ea9183a853d7e98d7b31e107f664f` |
| `athis_autopilot/model_policy.py` | `c9bd74b9bf07e28888183c4783f3a7d4f4556d00e701f4551d136e00fbfaaf35` |
| `athis_autopilot/supervisor.py` | `bb4f1082fa06b20731ff721f4a5d98ee6b30704ed1cd8d17e3a57d6fed44f7fb` |
| `athis_autopilot/bridge.py` | `77b57896e64d560d1b2496aa81a34098f6eb84623c95c41addc7eb96913fffb0` |

The final FROZEN_HASHES.json also binds business source, private rubric, protocol, exact dependency files and fixed external probe-interpreter identity. Its own byte identity must be bound by the operator's approval. A later executable change requires renewed static review; a modified acceptance asset invalidates this preparation version under EVALUATION_CONTRACT.md.

## Inspected effects and boundaries

The primary command is the existing virtual-environment Python running `-B -m evaluations.m3_blind_01.run_trial --runtime-go M3-BLIND-01-V1`, from Pello. Fixed child entry points are the native sandbox's literal file-read canary code, existing non-inference capability probe, existing `athis_autopilot.codex_worker --serve`, and `-B -m evaluations.m3_blind_01.reconstruct <new-temp-root>`. Subprocess argument vectors are constructed from frozen code and host paths, never from model output. The driver does not import or execute generated product code, use eval/exec, invoke an executor, run generated tests, call n8n or pass model text to a shell.

Writes are to a newly created `pello-m3-blind-01-*` TEMP directory: native Core SQLite initialization and existing tables, disposable Git workspaces, source copies, stage artifacts, request/response/usage evidence and separate Reviewer packet. New evidence JSON files are opened exclusively. No cleanup or upload is present. The child reconstruction uses a backend that raises if inference is requested; it constructs Core against the disposable database and compares the complete reconstructed result with the parent's persisted plan. This construction is not represented as a read-only SQLite operation.

Existing Core Git init/add/commit operations are bounded to disposable project workspaces. The revised runner clears inherited GIT_* environment variables, then applies process-local empty hooks/templates, disabled system/global attributes/config, signing disabled and consistent newline settings. It does not write the user's Git configuration or alter parent repository history. Git executable resolution, installed Python/SDK binaries and the trusted host remain environmental assumptions; this static review is not supply-chain attestation.

Model transport uses existing ChatGPT-authenticated SDK infrastructure. The non-inference probe records availability and usage windows, not credential values. Existing adapter configuration disables inherited MCP servers, apps/plugins, web search and model tool surfaces; supplied-context role overrides disable shell, host code, browser, computer, automatic project/skill/memory reading and network actions. Both permitted roles are planner/reviewer; the adapter rejects any executor and any actual model/effort other than `gpt-6.1-sol`/high. Future Coder assignments in a generated plan remain data.

The whole Pello repository, including rubric and preparation documents, is denied to the model's named supplied-context read profile. The host reads frozen business input for Core and only supplies the rubric to the final independent Reviewer after planning. New project/thread identities avoid preparation transcript inheritance. Before any Planner submission, the proposed native preflight must prove public canary readability and rubric read denial under normal and extended Windows absolute spellings. The fixed canary interpreter is outside the denied repository, avoiding the initial candidate's self-denied virtual-environment interpreter. The SDK worker separately checks effective profile identity, read-only/network-disabled sandbox and absent inherited instruction sources before submitting a turn. These controls must actually pass; static inspection cannot substitute for their runtime evidence. Finite path probes and same-user host control do not establish hostile-owner isolation or exhaust all filesystem aliases.

The final Reviewer gets the original source, complete persisted plan, private rubric and objective records in ordered, bounded JSON-string segments in one distinct Reviewer session. The transport receipts are acknowledgements only. Packet overflow or existing Core context refusal blocks without truncation. Final criterion coverage, actual distinct thread, frozen-file identities, fresh-process equality and SQLite integrity are checked deterministically before an all-PASS model grade can produce the validated outcome. No `approve_plan` call or fabricated engineering-test rows are used; native plan approval remains a separate lifecycle.

## Corrections inspected before this verdict

The initial candidate could self-deny its positive native probe interpreter, lose outcome evidence if close/export raised, and lacked repeated freeze checks/final deterministic gates. These were corrected in the reviewed candidate. Inherited Git redirection/config variables are cleared before scoped Git controls. The review did not edit executable code, business source or rubric; the coordinator made the corrections, and this Reviewer inspected the revised bytes.

## Residual limitations and runtime conditions

Planning has at most 12 charged Core turns/60 minutes; final review at most 10/40 minutes; the adapter permits at most 22 real calls and 100 minutes from adapter initialization, with each call at most 240 seconds and reduced by remaining bounds. Preflight, reconstruction, shutdown and evidence I/O add overhead. The proposed 110-minute operator watchdog is an operational requirement, not an implemented whole-driver wall-clock guarantee. STOP prevents new submissions and does not guarantee immediate cancellation of an in-flight turn.

The 400,000-token threshold is based on latest observed cumulative per-thread usage after responses. It cannot impose a provider-side hard cap; the final call can exceed it and missing SDK usage is not measured as actual zero consumption. The protocol accurately records these limits and requires evidence review if usage is absent. Catalog availability/quota, profile support, schema compatibility, full review capacity and code correctness remain runtime unknowns. A failed safety or availability gate must stop without weakening controls; a partial or failed plan must remain preserved. Same-owner malicious modification of trusted host code/state and arbitrary generated-code confinement are outside the claim.

No unresolved static defect was identified that would prohibit submitting this exact bounded candidate for explicit runtime approval. **Runtime GO remains pending. M3 has not executed or passed.**
