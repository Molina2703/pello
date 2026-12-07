# Run 02 execution protocol

From the `Pello` directory, use the SHA-256 of `FROZEN_HASHES.json` supplied in the preparation handoff. The launcher verifies that identity and each listed file before importing the runner.

```powershell
& .\evaluations\m3_blind_02\launch.ps1 -Mode Preflight -ManifestSha256 <manifest-sha256>
& .\evaluations\m3_blind_02\launch.ps1 -Mode Runtime -ManifestSha256 <manifest-sha256>
```

The first command is preparation. The second requires explicit owner GO for this manifest. The launcher runs the existing `.venv/Scripts/python.exe` with these exact argument vectors and records each invocation in a separate, exclusively created evidence directory.

```text
-B -m evaluations.m3_blind_02.run_trial --preflight
-B -m evaluations.m3_blind_02.run_trial --runtime-go M3-BLIND-02-V1
```

The child environment sets `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1` and `PYTHONNOUSERSITE=1`, and clears inherited `PYTHONPATH` and `PYTHONHOME` for predictable imports. The driver scopes Git configuration to its process and fresh repositories using empty hooks/templates and excluding global/system configuration and attributes. Existing SDK authentication is consumed by the host through ChatGPT account routing. The model workspace contains the normal Core-produced planning files in a new TEMP root.

Preparation runs the existing native `codex.exe sandbox -P pello_supplied_context` mechanism with a literal read-only Python canary program. It checks a public file and the original private rubric using normal and extended Windows absolute paths. It also runs the existing `athis_autopilot.model_policy` capability probe and `athis_autopilot.codex_worker` twice through `run_codex(prepare_only=True)` against an empty disposable workspace. The worker verifies the effective named profile, no instruction sources and read-only sandbox with network disabled before its prepare-only return. Role diagnostics send an empty prompt file and produce two distinct thread IDs, which are discarded from runtime inputs. Preparation captures current repaired `RequirementAnalysis` wire schema and creates no Core project, journal or model turn.

Runtime repeats denied reads and capability checks, then uses `ProductPlanningCore.create_project(SPEC, project_id='m3-blind-02', max_turns=12, duration_minutes=60)` and `plan_product`. The frozen guard checks the business specification in the first submitted context, private evaluation markers on planning-project prompts, fresh initial role thread paths and each Core reservation's `strict-planning-output/1` marker. The canonical hash of each actual backend schema argument must equal the native request hash and the schema must equal the written artifact. The existing SDK worker checks named-profile identity before each fresh thread's first turn, preserves submission receipts and uses independent role sessions. Each completed receipt must correlate to the actual returned role thread.

The child reconstruction command is `.venv/Scripts/python.exe -B -m evaluations.m3_blind_02.reconstruct <runtime-temp-root>` from Pello with a backend that raises on inference. The complete parsed result must match the native plan. The final Reviewer gets the rubric from its original file only after planning and reconstruction. One Reviewer session receives all packet segments and grades C01–C18 using the existing `_invoke` interface. The driver records its rubric verdict separately from production plan approval.

The native runtime folder is printed as `PRESERVE_TRIAL_ROOT`. Retain it including SQLite, Git, exact prompts, source/plan artifacts, operation inputs and schemas, SDK receipts/raw responses and logs. The launcher stores stdout, stderr, exit, command, wall time and watchdog evidence under `execution_02/`. The driver writes `schema-transport-check.json` per invocation, exports native tables and SQLite integrity, prompt measurements, usage where returned, raw rubric grade and final outcome. Fresh reconstruction stdout, stderr and exit are captured. Full review packet and rubric-related prompts stay in the disposable host evidence area. Report summaries can link those records without exposing rubric content.

Provider and structural failures retain the native rejected schema or output and the earliest actual error. Core's 55,000-character guard remains in effect. A terminal prompt refusal records available `_prompt` phase and size from its traceback without writing that rejected prompt. Successful prompts are measured from native files. Preserve the complete review packet if its segments exceed capacity or remaining charges. A watchdog termination preserves partial files and uncertain operations. Existing Core bounded architecture correction is part of one native planning attempt. The launcher reserves a single runtime evidence directory, so resume requires separate disposition of the preserved operation rather than a new launch under Run 02.
