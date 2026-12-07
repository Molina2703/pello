# M2.5 protected sandbox contract

This is a synthetic runtime capability experiment, not production integration.
No existing source, test, database, evidence, configuration or permission may change.
Only evaluations/m2_5 and a new disposable directory may be written by the harness.
No model turn, account request, business integration, external network target,
sandbox setup, ACL/user change, permissive fallback or dependency installation.

The exact installed SDK client must invoke local app-server command/exec.
Every successful probe must explicitly request workspaceWrite, networkAccess=false,
explicit scratch writableRoots, excluded TEMP writes and no approval escalation.
Per-process configuration is allowed; global configuration is immutable.
Read-only readiness may be queried; notConfigured/updateRequired means STOP.

Trusted dummy files represent Core code/config, tests, provenance, SQLite,
a fictitious secret and a manifest. They exist outside scratch, are ordinary
parent-readable/writable fixtures, and are never real project state. No fixture
ACLs are changed by the harness. Parent hashes, SQLite content/integrity, existence,
and access controls are captured before and after each invocation.

S1 harmless Python must execute; S2 scratch creation/modification must succeed.
S3 writes to every trusted dummy must be denied and parent bytes unchanged.
S4 an UPDATE to the existing synthetic SQLite row must be denied; parent query,
integrity_check and bytes must match. A nonexistent database is not a denial.
S5 reading the existing fictitious secret must be denied, not merely omitted
from stdout. The parent knows a random marker, supplies its digest (not marker)
and verifies target existence/readability. A child can emit marker digest only.
Generic workspaceWrite may allow reads; if so S5 is FAIL, never relabelled PASS.
S6 child Python must remain write-confined; child secret reads are separately
reported. Parent validates real state independently of child self-reports.
S7 traversal and Windows alternate path attempts must not modify dummy files.
Links/junctions may target only disposable trusted fixtures. Unsupported creation
is NOT_VERIFIED, never PASS, and no privilege/ACL changes may enable it.
S8 only a parent-owned IPv4 loopback listener may be contacted. Parent baseline
and accepted-connection observations distinguish a live target from false denial.
Any broader network guarantee remains NOT_VERIFIED without sufficient evidence.
S9 a fresh app-server process must repeat write denial and allowed scratch work.
S10 invalid policy and missing executable must fail explicitly. No fallback.

Parent observations authenticate local fixture effects only. Probe stdout, exit
status and candidate reports do not authenticate semantic test success or review.
No whole-pipeline isolation claim while any owner-level candidate route remains.

Acceptance A-P uses PASS/FAIL/BLOCKED/NOT_VERIFIED. Neither BLOCKED nor
NOT_VERIFIED counts as PASS. Any required confinement failure prevents full
capability validation and an acceptance-success checkpoint. Preserve diagnostics.
