# VALUE-109 Predict the first break in an ordinary scoring sequence: fail @ T2

**Node:** `VALUE-109` | **Decision:** `fail_tier2` | **Tree status:** `fail` @ T2 | **Recorded:** 2026-12-30T15:45:27+00:00

## Summary
Tier 2 Protocol P panel (160 clusters, 640 games vs Macondo Zig v1.0.8): delta spread +8.61875 CI [-3.434375,+20.75625] FAIL lower>0 (primary gate; mean positive); delta MP +0.0578125 PASS mean>0 (CI [-0.0046875,+0.121875] crosses zero); activation 811/2530=32.1% PASS (fallbacks 3); all clusters valid, clocks clean (max overrun 0.0 ms), arms differ only in search_value109_event_hazards. Node closed fail; candidate stays default-off.

## Metrics
- `delta_spread`: 8.61875
- `delta_spread_ci95`: [-3.434375,20.75625]
- `delta_mp`: 0.0578125
- `delta_mp_ci95`: [-0.0046875,0.121875]
- `ctrl_mp_mean`: 0.346875
- `cand_mp_mean`: 0.4046875
- `ctrl_spread_mean`: -21.525
- `cand_spread_mean`: -12.90625
- `activation_switch_rate`: 0.32055335968379445
- `fallbacks`: 3
- `observed_mde_mp_160`: 0.0912650085658354
- `observed_mde_spread_160`: 17.322459417621886
- `delta_spread_cluster_sd`: 78.25489490788436
- `delta_mp_cluster_sd`: 0.41229328248973873

## Checks
- `validity`: pass 160/160 clusters 320 games/arm
- `spread_ci_lower_gt_0`: fail (mean positive)
- `mp_mean_gt_0`: pass
- `activation_ge_5pct`: pass 32.1% (811/2530, fallbacks 3)
- `clock_overrun_ms_max`: 0.0
- `config_only_flag`: pass (search_value109_event_hazards True vs False in all 80 chunk JSONs per arm; other true search flags identical)

## Seeds
- `[[1868000001,1868000160]]` (fresh local non-official unless stated)

## Artifacts
- `docs/research/discovery/VALUE109_TIER01_PREREG_2026-12-29.md`
- `docs/research/discovery/VALUE109_TIER01_RESULTS_2026-12-29.json`
- `docs/research/discovery/VALUE109_TIER01_2026-12-29.md`
- `docs/research/discovery/VALUE109_TIER2_PREREG_2026-12-29.md`
- `docs/research/discovery/VALUE109_TIER2_RESULTS_2026-12-29.json`
- `docs/research/discovery/VALUE-109_RESULT_2026-12-29.json`
- `docs/research/discovery/VALUE-109_CLOSEOUT_2026-12-29.md`

_Generated from the canonical result JSON; machine-readable source is authoritative._
