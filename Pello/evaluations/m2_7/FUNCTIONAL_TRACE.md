# Functional trace

Reproduce `.venv/Scripts/python.exe -B -m evaluations.m2_7.run_trace` with PYTHONPATH=tests;. Full structured associations, source/analysis/node digests, exact decisions and synthetic witness, raw/original and effective blockers, dependencies, revision 1, completion inputs and manifest restrictions are in trace.json. No persistent production completion state is modified.

| Scenario | W05 effective blockers | Classification |
|---|---|---|
| Original, no decision, W04 incomplete | dependency:W04; specification:ISS-bf95e4f6bde7 | blocked |
| Original, synthetic W01-W04 complete | specification:ISS-bf95e4f6bde7 | blocked |
| Revised, no review, synthetic W01-W04 complete | specification:ISS-bf95e4f6bde7 | blocked |
| Revised, Planner registration masquerading as review | Rejected; baseline still has R32 blocker | rejected/blocked |
| Revised, valid exact offline decision, W04 incomplete | dependency:W04 | blocked |
| Revised, valid exact offline decision, synthetic W01-W04 complete | none | ready for local protected-test preparation |

Only (W05, REQ-d629a771df52, ISS-bf95e4f6bde7) is excluded for W05. W04's separate existing R19 distinction remains isolated. R32 and the composite both remain issue-associated on W08. W06 retains specification:ISS-f1ee3142ec14; W07 has authorization, W05 dependency, four agency resources and two agency issues; W08 retains those plus R32 and W07 dependency. Actual completed set is empty; synthetic completion is a test argument. Planning-ready is not business implementation or task completion. All execution_authorized values false; assembled manifest is isolated_offline_scope and rejected by ordinary execution creation/resume tests.
