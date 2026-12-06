# M904 results: cached ranker × decision budget

Analysis date: 2026-11-30T12:01:51.307070+00:00
Eight integrity-passing seed clusters; 64 complete games. One preregistered analysis was run after collection.

## Cluster-level spread contrasts

| Contrast | Mean points/game | 95% two-sided t interval | One-sided 95% lower |
|---|---:|---:|---:|
| Cache vs recompute at 500 ms | -9.1 | -51.5 to 33.4 | -43.1 |
| Cache vs recompute at 400 ms | -30.8 | -87.0 to 25.5 | -75.9 |
| 400 vs 500 ms, recompute ranker | 26.7 | 2.7 to 50.7 | 7.4 |
| 400 vs 500 ms, cached ranker | 5.0 | -29.7 to 39.7 | -22.8 |
| Ranker × budget interaction | -21.7 | -58.5 to 15.1 | -51.2 |
| Package: cached 400 vs recompute 500 ms | -4.1 | -56.1 to 48.0 | -45.8 |

## Absolute spread and package thinking time

| Arm | Mean spread | 95% two-sided t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| recompute_500ms | -22.6 | -67.9 to 22.8 | 4394.7 | 8-0-8 |
| cached_500ms | -31.6 | -81.5 to 18.2 | 4311.8 | 5-0-11 |
| recompute_400ms | 4.1 | -47.4 to 55.7 | 3531.3 | 7-0-9 |
| cached_400ms | -26.6 | -90.4 to 37.1 | 3603.9 | 5-0-11 |

Package treatment/control geometric thinking-time ratio: **0.821**, one-sided 95% upper bound **0.858**.

## Resource and root-diagnostic totals

| Metric | recompute_500ms | cached_500ms | recompute_400ms | cached_400ms |
|---|---:|---:|---:|---:|
| Total Mitsake decision wall (ms) | 70315.829 | 68988.081 | 56501.067 | 57663.193 |
| Mean full-game wall (s) | 364.330 | 346.534 | 344.184 | 398.492 |
| Completed depth-2 trials | 8712 | 8655 | 7939 | 8380 |
| Depth-1 fallback trials | 169 | 178 | 167 | 184 |
| Depth-2 cap hits | 181 | 180 | 182 | 188 |
| Decision deadline overruns | 0 | 0 | 0 | 0 |
| Deadline overruns >100 ms | 0 | 0 | 0 | 0 |
| Macondo helper wall (s) | 5758.216 | 5474.916 | 5449.636 | 6317.535 |
| Macondo helper CPU (s) | 22575.684 | 21522.364 | 21426.725 | 24849.469 |
| Mitsake panel CPU (s) | 144.140 | 138.460 | 126.350 | 132.040 |
| Total arm elapsed wall (s) | 5878.514 | 5590.735 | 5554.107 | 6423.293 |
| Traced search decisions | 188 | 185 | 191 | 194 |
| Traced candidate roots | 3142 | 3204 | 2992 | 3322 |
| Selected below equity-top roots | 0 | 0 | 0 | 0 |
| Decisions without root support | 7 | 0 | 11 | 1 |
| Exact endgame solves | 2 | 2 | 4 | 4 |
| Exact endgame nodes | 1357 | 977 | 1631 | 742 |

## Frozen package gates

- PASS: `minimum_valid_clusters_7`
- FAIL: `package_noninferiority_one_sided_95_lower_gt_minus_5`
- FAIL: `package_absolute_mean_at_least_plus_10`
- FAIL: `package_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `package_time_geometric_ratio_one_sided_upper_below_0_90`

**Decision:** At least one package gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, detailed per-game/root data, uncertainty, and SHA256 hashes.
