# EX-106 — NWL23 formal rung 1: depth-2 @ 1200 ms (klv2 Python rollout)

**Post:** EX-105 klv2 rollout routing (mean −18.1, still ambiguous).

## Hypothesis

Shallow 2-ply rollout with Macondo-aligned leaves (Python path; Rust depth-2 still uses placeholder leaves) improves spread vs `macondo-hasty-cgp` toward **significant_win**, mirroring EX-069 on ENABLE level5-prob.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| `search_rollout_depth` | **2** |
| `search_rollout_depth_ms_cap` | **1200** |
| Other kwargs | champion (trials=4, candidates=6, legacy, max_score) |
| Seeds | `20262491` … `20262500` |
| Games | 10 |

## Gates

S4 `classify_prefix_panel` defaults.
