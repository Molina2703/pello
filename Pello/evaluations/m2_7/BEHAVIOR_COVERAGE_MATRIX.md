# Coverage matrix

| Original obligation | Source | Representation | Node | Remaining blocker / verification |
|---|---|---|---|---|
| Require documented resolution before another attempt | L24; original R32 | New refusal decomposition covers absence only; original R32 unchanged covers full conditional rule | W05 local refusal, W08 positive recovery | Inherit recovery issue by default; narrow synthetic scope excludes W05 refusal hit only; W05-AC07 |
| Ordinary approval and exact authorization remain prerequisites | L19/24; R32 dependencies | Original REQ-3e5173a00d0d, REQ-81d8c8fd191a unchanged | W05/W07/W08 | Authorization/resources on external nodes; W05-AC01-04 |
| Unknown/timeouts and no automatic retry | L24 | Original REQ-70cc26e44095 unchanged | W05/W07 | W05-AC07; no positive evidence acceptance |
| Four outcome classes and exact links | L24 | Original REQ-84510ef4d5fe unchanged | W05/W07/W08 | W05-AC05/07 |
| Explicit registration evidence, no ownership inference | L22/24 | Original REQ-4449728ccdd6 unchanged | W05/W07 | W05-AC05/06 |
| History survives restart | L31 | Original global REQ-27ff0d0836a6 | All; W05 history | W05-AC10 |
| Existing composite local safeguards | L24/31; source_related REQ-2504701e6d3a | Preserved verbatim; moved to W08 as redundant integration use/verification of W05's safeguards | W08 consumes W05 | R32 issue remains; no exclusion on composite |
| Live submission and duplicate handling | L22/24; original R32 | Original R32 and integration requirements unchanged | W08 | Recovery, agency, resources, authorization, W05/W07 prerequisites |
| P-7 claims and positive approval | L17 | Original R18/R19 unchanged | W06 | R19 issue remains, no selected claim |

This is explicit association correction, not deletion. All previous requirements remain in normalized analysis. Existing composite's source_related relation and issue remain; only its coverage placement changes. W08 cannot claim to implement W05's local history alone. Its integration verification depends on W05 and is still blocked. No ninth node or graph contract change.
