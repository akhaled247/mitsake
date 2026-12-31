# VALUE-104 Attribute delayed returns across consecutive own decisions: fail @ T2

**Node:** `VALUE-104` | **Decision:** `fail_tier2` | **Tree status:** `fail` @ T2 | **Recorded:** 2026-12-30T10:26:20+00:00

## Summary
Tier 2 Protocol P panel (160 clusters, 640 games vs Macondo Zig v1.0.8): delta spread +6.090625 CI [-5.221875,+17.39375] FAIL lower>0 (primary gate); delta MP +0.03125 PASS mean>0 (CI [-0.0328125,+0.0953125] crosses zero); activation telemetry not evidenced (value104 diagnostics keys omitted from panel summaries by a wiring omission fixed post-panel in 95fa7bbb; hook activation verified by unit tests and nonzero arm deltas); all clusters valid, clocks clean (max overrun 0.0 ms), arms differ only in search_value104_option_value. Node closed fail; candidate stays default-off.

## Metrics
- `delta_spread`: 6.090625
- `delta_spread_ci95`: [-5.221875,17.39375]
- `delta_mp`: 0.03125
- `delta_mp_ci95`: [-0.0328125,0.0953125]
- `ctrl_mp_mean`: 0.378125
- `cand_mp_mean`: 0.409375
- `ctrl_spread_mean`: -18.965625
- `cand_spread_mean`: -12.875
- `activation_switch_rate`: None
- `observed_mde_mp_160`: 0.092215694308125
- `observed_mde_spread_160`: 16.19298286585725
- `delta_spread_cluster_sd`: 73.15243995455675
- `delta_mp_cluster_sd`: 0.4165880428964287

## Checks
- `validity`: pass 160/160 clusters 320 games/arm
- `spread_ci_lower_gt_0`: fail
- `mp_mean_gt_0`: pass
- `activation_ge_5pct`: not_evidenced (panel telemetry omitted value104 diagnostics keys; wiring omission fixed post-panel in 95fa7bbb; hook firing verified by unit tests and nonzero arm deltas)
- `clock_overrun_ms_max`: 0.0
- `config_only_flag`: pass (search_value104_option_value True vs False in all 80 chunk JSONs per arm; other true search flags identical)

## Seeds
- `[[1842000001,1842000160]]` (fresh local non-official unless stated)

## Artifacts
- `docs/research/discovery/VALUE104_TIER01_PREREG_2026-12-29.md`
- `docs/research/discovery/VALUE104_TIER01_RESULTS_2026-12-29.json`
- `docs/research/discovery/VALUE104_TIER01_2026-12-29.md`
- `docs/research/discovery/VALUE104_TIER2_PREREG_2026-12-29.md`
- `docs/research/discovery/VALUE104_TIER2_RESULTS_2026-12-29.json`
- `docs/research/discovery/VALUE-104_RESULT_2026-12-29.json`
- `docs/research/discovery/VALUE-104_CLOSEOUT_2026-12-29.md`

_Generated from the canonical result JSON; machine-readable source is authoritative._
