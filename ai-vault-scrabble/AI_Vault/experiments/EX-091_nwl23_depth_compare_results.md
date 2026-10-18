# EX-091 — NWL23 depth compare results

**Disposition:** **ambiguous** → `ladder_search_depth=1` (depth-1 @ 2500 ms cap for EX-092–096).

| Metric | Value |
| --- | --- |
| Mean Δspread (d2 − d1) | **+6.8** (95% CI −61.8 to +75.4) |
| `depth_compare_gate` | **ambiguous** |
| Opponent | `macondo-level5-prob` |
| Wall (paired run) | ~111 s |
| Seeds | `20262271`–`20262280` |

Artifacts:

- `bench-external/EX-091_nwl23_depth_compare_20262271.json`
- `..._depth1.json`, `..._depth2.json`

Per EX-080 / MITSAKE precedent, ambiguous does **not** justify depth-2 on the NWL23 ladder; champion defaults unchanged.
