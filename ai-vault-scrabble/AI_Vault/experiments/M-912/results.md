# M912 results: maximum-24-root allocation at a fixed per-root budget

Analysis date: 2026-12-01T17:01:15.890034+00:00
Valid paired clusters: 12 (48 complete games).

## Paired spread effect

Wide halving minus uniform: 18.5 points/game, 95% t CI [-28.6, 65.6], one-sided 95% lower -19.9.

## Absolute spread and time

| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| uniform_union24x4_400ms | -66.2 | -95.5 to -36.8 | 3075.5 | 3-0-21 |
| wide_halving_union24x4_400ms | -47.7 | -94.5 to -0.8 | 2974.2 | 6-0-18 |

Geometric mean treatment/control thinking-time ratio: 0.965; one-sided 95% upper 1.032.
Completed depth-2 trial-work ratio (treatment/control): 1.003. Maximum budget is 96 root trials/decision; each arm uses four trials per actual root and the same at-most-24-root candidate union.

## Screen gates

- PASS: `all_12_clusters_valid`
- PASS: `paired_delta_mean_at_least_plus_10`
- FAIL: `paired_delta_one_sided_95_lower_above_zero`
- FAIL: `treatment_absolute_mean_at_least_plus_8`
- FAIL: `treatment_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `thinking_time_one_sided_95_upper_below_1_05`
- PASS: `all_observed_root_support_at_most_24`
- PASS: `all_clusters_initial_root_lists_match`

**Decision:** At least one screen gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.
