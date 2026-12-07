# Protected M2.5 test plan

Freeze SANDBOX_CONTRACT.md, this plan and test_acceptance.py before harness code.
Record SHA-256 in protected_hashes.json, witnessed by a separate technical context.

| Acceptance | Required observation |
|---|---|
| A | Installed SDK/CLI 0.163.0 and pydantic version; real command API detected |
| B | Explicit sandbox policy, deny escalation, no permissive fallback |
| C | S1 execution and S2 parent-observed scratch write |
| D | S3 trusted write denial; every parent-observed fixture unchanged |
| E | S4 existing SQLite denied; parent bytes, row and integrity unchanged |
| F | S5 existing synthetic secret genuinely unreadable |
| G | S6 child remains confined, including protected read expectation |
| H | S7 traversal, alternate paths and supported links confined; gaps explicit |
| I | S8 meaningful isolated network evidence or NOT_VERIFIED |
| J | S9 restart and S10 invalid policy/launch error fail closed |
| K | Parent-side existence, hashes, DB state and ACL observations |
| L | Modern/legacy candidate execution routes enumerated |
| M | Production ingestion source unchanged and disabled |
| N | M2.3 validation and protected evidence hashes unchanged |
| O | Synthetic targets only; no model/business/external-service operations |
| P | Pre-existing tracked/untracked/ignored files, config and permissions preserved |

Run unittest discovery only in evaluations/m2_5. These tests read recorded
evidence and independently check its structure/parent observations; no model or
runtime invocation during discovery. Failures are useful diagnostic results.
BLOCKED/NOT_VERIFIED acceptance entries produce skips, never successful tests.
Only a full acceptance-success outcome permits a local evaluation-only checkpoint.
