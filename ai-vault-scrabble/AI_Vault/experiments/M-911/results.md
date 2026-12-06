# M911 results: 24-root allocation at a fixed nominal budget

Analysis date: 2026-12-01T11:14:21.826985+00:00
Valid paired clusters: 12 (48 complete games).

## Paired spread effect

Wide halving 24x4 minus uniform 24x4: -44.1 points/game, 95% t CI [-90.1, 1.9], one-sided 95% lower -81.7.

## Absolute spread and time

| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| uniform_24x4_400ms | -6.4 | -52.2 to 39.4 | 3244.9 | 10-0-14 |
| wide_halving_24x4_400ms | -50.5 | -76.2 to -24.9 | 3192.3 | 6-0-18 |

Wide halving 24x4/uniform 24x4 thinking-time geometric ratio: 0.983; one-sided 95% upper 1.048.
Completed depth-2 trial-work ratio (treatment/control): 1.026. Nominal budget is 96 root trials/decision in both arms; realized work can be lower when fewer legal roots exist.

## Screen gates

- PASS: `all_12_clusters_valid`
- FAIL: `paired_delta_mean_at_least_plus_10`
- FAIL: `paired_delta_one_sided_95_lower_above_zero`
- FAIL: `treatment_absolute_mean_at_least_plus_8`
- FAIL: `treatment_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `thinking_time_one_sided_95_upper_below_1_05`

**Decision:** At least one screen gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.
