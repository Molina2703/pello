# Requirement and issue traceability

All 35 original requirement IDs remain in `candidate.json`; `results.json` records the ID-coverage check. Original source anchors and original issues remain unchanged. This is necessary, not sufficient, for complete semantic coverage. Traceability sidecar is evidence only, not an existing supported typed relation.

| Source and original | Derived/local scope | Conditional scope and issue |
|---|---|---|
| Source spec line 17; R18 `REQ-81260edf4501`; `SRC-2c7e94188caf`, `SRC-db02d85fb7ca` | W03 and W06 retain both A–B deed and C–D client claims, no selection, and recording conveyancer resolution. | No resolution supplied. W04 depends on W03. |
| Source line 17; R19 `REQ-a1663f1f646d`; `SRC-2c7e94188caf`, `SRC-5fbfc3bf87e5` | `REQ-81781a1ce217` on W04: independent review, disputed labels and refusal. | Original remains W06, directly blocked by `ISS-f1ee3142ec14`. W06 also waits for W03/W04. |
| Source lines 4, 22, 24; R26 `REQ-abbdba73eef5`; `SRC-128c5a7f7579`, `SRC-eb160f704d1f`, `SRC-6c8805b922f1` | Local authorization/preflight is already represented by other original requirements and W05 contracts. | Original remains W07/W08; `ISS-69a8509a76a6`, `ISS-34ee2e748ce4`, four absent agency resources, external authorization and dependencies remain. Exact package, project, parcel set and destination require separate principal authorization. |
| Source line 24; R32 `REQ-ac41f72c9167`; `SRC-eb160f704d1f`, `SRC-128c5a7f7579` | Source-grounded related safeguard `REQ-2504701e6d3a` on W05: unknown classification/history and no unauthorized retry. Original R32 itself describes conditional repeat eligibility. | Original remains W08 with `ISS-bf95e4f6bde7`, W05/W07 dependencies and all R26 restrictions. No assumed outcome resolution. |

The proposed links are a manual, provisional evidence mapping, not a validated parent relation. Other original coverage and semantic obligations require review beyond set membership. See candidate contract rules and criteria for source anchors, including W04-AC04 and W05-AC07.
