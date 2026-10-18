# EX-098 — NWL23 HASTY depth-2 @ 1200 ms (Track B)

| Metric | Value |
| --- | --- |
| Mean spread | **−47.0** (95% CI −85.7 to −8.3) |
| W–D–L | 2–0–8 |
| Score rate | 0.20 |
| `classify_prefix_panel` | **crushed** (mean ≤ −40) |
| Wall | 99.8 s |
| Kwargs | depth **2**, cap **1200** ms, trials=4, candidates=6 |
| Seeds | `20262401`–`20262410` |

Artifact: `bench-external/EX-098_nwl23_hasty_depth2_20262401_10games.json`

**Note:** JSON `search_rollout_depth` was wrongly stamped **1** by `merge_external_scores` (fixed post-run in code); gameplay used CLI depth-2 per `ex043_macondo_panel.py`.

**Disposition:** **NO_ADOPT** — worse than depth-1 EX-097 (+25.9 ambiguous). Ladder head stays **BLOCKED** at HASTY. Per session budget: no further Track B knob on HASTY this session; owner decision on lua-oracle mismatch (see `STRENGTH_CROSS_DISCIPLINE_NOTES.md` § NWL23 HASTY).
