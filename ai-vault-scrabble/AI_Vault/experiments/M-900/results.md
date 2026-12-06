# M900 results: cached one-pass ranking with 20% lower decision cap

Analysis date: 2026-11-30T03:15:11.091940+00:00
Protocol: `M-900_onepass_reduced-budget_preregistration.md`; 8 valid seed clusters, 32 complete games.
Integrity: all 8 clusters passed; source/binary freezes and paired initial rack/bag fingerprints matched. Analysis was run once after collection.

## Preregistered primary results

- Treatment minus control spread: **-35.3 points/game** (cluster-level two-sided 95% t interval -81.1 to 10.5); one-sided 95% lower bound -72.0.
- Treatment absolute spread: **-53.4 points/game** (two-sided 95% t interval -139.7 to 33.0).
- Mitsake total decision wall: geometric treatment/control ratio **0.797**; one-sided 95% upper bound **0.809**.

| Cluster seed | Control spread | Treatment spread | Delta | Control thinking ms/game | Treatment thinking ms/game | Time ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 20297488 | 39.5 | 31.5 | -8.0 | 4110.6 | 3314.3 | 0.806 |
| 20297489 | -132.5 | -132.5 | 0.0 | 4186.4 | 3380.6 | 0.808 |
| 20297490 | -20.5 | -30.0 | -9.5 | 4198.1 | 3281.1 | 0.782 |
| 20297491 | -30.0 | -174.0 | -144.0 | 4036.3 | 3086.8 | 0.765 |
| 20297492 | -29.0 | -89.5 | -60.5 | 4236.3 | 3438.8 | 0.812 |
| 20297493 | -96.5 | -163.5 | -67.0 | 3688.9 | 3006.5 | 0.815 |
| 20297494 | 46.0 | 18.5 | -27.5 | 3763.6 | 2962.7 | 0.787 |
| 20297495 | 78.5 | 112.5 | 34.0 | 4126.8 | 3311.0 | 0.802 |

## Resource and search totals

| Metric | Control | Treatment |
|---|---:|---:|
| Mean search spread (points/game) | -18.062 | -53.375 |
| Total Mitsake decision wall (ms) | 64694.336 | 51563.513 |
| Mean Mitsake decision wall (ms/game) | 4043.396 | 3222.720 |
| Mean full game wall (s) | 319.060 | 343.333 |
| Search wins | 9 | 6 |
| Search draws | 0 | 1 |
| Search losses | 7 | 9 |
| Completed depth-2 trials | 32234 | 29121 |
| Depth-1 fallback trials | 140 | 153 |
| Depth-2 cap hits | 146 | 161 |
| Decision deadline overruns | 0 | 0 |
| Deadline overruns >100 ms | 0 | 0 |
| Maximum deadline overrun (ms) | 0.000 | 0.000 |
| Macondo helper wall (s) | 5039.674 | 5441.138 |
| Macondo helper CPU (s) | 19779.022 | 21362.709 |
| Mitsake panel process CPU (s) | 127.000 | 115.460 |
| Total arm elapsed wall (s) | 5147.516 | 5536.455 |
| Exact endgame solves | 3 | 6 |
| Exact endgame nodes | 2089 | 476 |

## Frozen gates

- PASS: `minimum_valid_clusters_7`
- FAIL: `noninferiority_lower_one_sided_gt_minus_5`
- FAIL: `treatment_absolute_mean_at_least_plus_10`
- FAIL: `treatment_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `thinking_time_geometric_ratio_one_sided_upper_below_0_90`

**Decision:** At least one screen gate failed; do not promote this package. Diagnose with new data, not these seeds.
No champion/default change is authorized. This screen does not establish that Mitsake beats the full strength ladder.
See `analysis.json` for per-game data, uncertainty calculations, raw artifact hashes, and limitations.
