# EX-105 — NWL23 klv2-aligned rollout (Python fallback)

| Metric | Value |
| --- | --- |
| Mean spread | **−18.1** (95% CI −54.1 to +17.9) |
| W–D–L | 5–5 |
| `classify_prefix_panel` | **ambiguous** |
| vs EX-099 | −26.3 → −18.1 (modest lift) |
| Wall | 41.5 s |

Artifact: `bench-external/EX-105_nwl23_hasty_cgp_klv2_rollout_20262481_10games.json`

**Mechanism:** Rust `search_choose` used placeholder `TILE_LEAVE`; NWL23 panels now route rollout through Python `leave_value` + `NWL23.klv2` when klv2 is on disk.
