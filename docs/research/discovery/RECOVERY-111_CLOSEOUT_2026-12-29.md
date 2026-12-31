# RECOVERY-111 Price time until a rack can score normally again: fail @ T2

**Node:** `RECOVERY-111` | **Decision:** `fail_tier2` | **Tree status:** `fail` @ T2 | **Recorded:** 2026-12-30T13:10:02+00:00

## Summary
Tier 2 Protocol P panel (160 clusters, 640 games vs Macondo Zig v1.0.8): delta spread -1.36875 CI [-6.609375,+3.878125] FAIL mean>0 and CI lower>0 (primary gate); delta MP -0.01875 FAIL mean>0 (CI [-0.046875,+0.009375]); activation 101/1304=7.7% PASS (fallbacks 2); all clusters valid, clocks clean (max overrun 0.0 ms), arms differ only in search_recovery111_price. Node closed fail; candidate stays default-off.

## Metrics
- `delta_spread`: -1.36875
- `delta_spread_ci95`: [-6.609375,3.878125]
- `delta_mp`: -0.01875
- `delta_mp_ci95`: [-0.046875,0.009375]
- `ctrl_mp_mean`: 0.425
- `cand_mp_mean`: 0.40625
- `ctrl_spread_mean`: -13.890625
- `cand_spread_mean`: -15.259375
- `activation_switch_rate`: 0.07745398773006135
- `fallbacks`: 2
- `observed_mde_mp_160`: 0.040958926350659404
- `observed_mde_spread_160`: 7.575477419726921
- `delta_spread_cluster_sd`: 34.222518585017774
- `delta_mp_cluster_sd`: 0.1850335682616746

## Checks
- `validity`: pass 160/160 clusters 320 games/arm
- `spread_ci_lower_gt_0`: fail (mean also negative)
- `mp_mean_gt_0`: fail
- `activation_ge_5pct`: pass 7.7% (101/1304, fallbacks 2)
- `clock_overrun_ms_max`: 0.0
- `config_only_flag`: pass (search_recovery111_price True vs False in all 80 chunk JSONs per arm; other true search flags identical)

## Seeds
- `[[1866000001,1866000160]]` (fresh local non-official unless stated)

## Artifacts
- `docs/research/discovery/RECOVERY111_TIER01_PREREG_2026-12-29.md`
- `docs/research/discovery/RECOVERY111_TIER01_RESULTS_2026-12-29.json`
- `docs/research/discovery/RECOVERY111_TIER01_2026-12-29.md`
- `docs/research/discovery/RECOVERY111_TIER2_PREREG_2026-12-29.md`
- `docs/research/discovery/RECOVERY111_TIER2_RESULTS_2026-12-29.json`
- `docs/research/discovery/RECOVERY-111_RESULT_2026-12-29.json`
- `docs/research/discovery/RECOVERY-111_CLOSEOUT_2026-12-29.md`

_Generated from the canonical result JSON; machine-readable source is authoritative._
