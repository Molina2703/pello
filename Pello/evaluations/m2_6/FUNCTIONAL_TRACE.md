# Functional trace

Reproduce: from Pello, set PYTHONPATH=tests;. and run `.venv\Scripts\python.exe -B evaluations/m2_6/baseline_trace.py`. Uses ignored historical understand result and temporary Core database; output is baseline_trace.json. No decision or production completion is written. Digests bind this fixture, not an external authorization.

Raw association: original REQ-ac41f72c9167 -> source_related REQ-2504701e6d3a -> W05; ISS-bf95e4f6bde7 affects both requirements. W05 has only the derived R32, plus eight unrelated requirements, and depends only on W04. W08 has original R32. No other issue independently blocks W05 in this candidate, although its dependency blocks it until W04 is complete.

| Scenario | W05 effective blockers | Classification |
|---|---|---|
| No decision; synthetic W01-W03 completed | dependency:W04; specification:ISS-bf95e4f6bde7 | blocked |
| No decision; synthetic W01-W04 completed | specification:ISS-bf95e4f6bde7 | blocked |
| Attempt source_related decision | Rejected by contract; no valid exclusion | blocked / no valid decision |
| Valid R32 decision | Not available for existing association | BLOCKED, not tested as ready |

W06 retains ISS-f1ee3142ec14. W07 retains authorization, W05 dependency, four agency resources and issues ISS-34ee2e748ce4/ISS-69a8509a76a6. W08 retains those plus ISS-bf95e4f6bde7 and dependency W07. Synthetic W04 completion is a validator input only, not real completion. execution_authorized=false. No M2.6 manifest assembled; historical M2.3 manifest and execution tests were rerun.
