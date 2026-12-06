# M908 results: uniform root breadth at a fixed nominal budget

Analysis date: 2026-12-01T06:04:58.884463+00:00
Valid paired clusters: 12 (48 complete games).

## Paired spread effect

Uniform 24x4 minus uniform 12x8: -4.6 points/game, 95% t CI [-71.3, 62.1], one-sided 95% lower -59.0.

## Absolute spread and time

| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| uniform_12x8_400ms | -49.3 | -108.8 to 10.2 | 3216.0 | 6-0-18 |
| uniform_24x4_400ms | -53.9 | -123.8 to 16.0 | 3253.0 | 8-0-16 |

Uniform 24x4/uniform 12x8 thinking-time geometric ratio: 1.010; one-sided 95% upper 1.049.
Completed depth-2 trial-work ratio (treatment/control): 0.968. Nominal budget is 96 root trials/decision in both arms; realized work can be lower when fewer legal roots exist.

## Screen gates

- PASS: `all_12_clusters_valid`
- FAIL: `paired_delta_mean_at_least_plus_10`
- FAIL: `paired_delta_one_sided_95_lower_above_zero`
- FAIL: `treatment_absolute_mean_at_least_plus_8`
- FAIL: `treatment_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `thinking_time_one_sided_95_upper_below_1_05`

**Decision:** At least one screen gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.
