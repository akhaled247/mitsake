# M905 results: progressive widening at 400 ms

Analysis date: 2026-11-30T17:24:31.134075+00:00
Valid paired clusters: 12 (48 complete games).

## Paired spread effect

Progressive minus uniform: -27.5 points/game, 95% t CI [-59.8, 4.8], one-sided 95% lower -53.8.

## Absolute spread and time

| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| uniform_400ms | -1.6 | -50.4 to 47.1 | 3477.1 | 9-0-15 |
| progressive_400ms | -29.1 | -84.2 to 25.9 | 3594.7 | 8-0-16 |

Progressive/uniform thinking-time geometric ratio: 1.033; one-sided 95% upper 1.083.

## Screen gates

- PASS: `all_12_clusters_valid`
- FAIL: `paired_delta_mean_at_least_plus_10`
- FAIL: `paired_delta_one_sided_95_lower_above_zero`
- FAIL: `progressive_absolute_mean_at_least_plus_8`
- FAIL: `progressive_absolute_two_sided_95_ci_lower_above_zero`
- FAIL: `thinking_time_one_sided_95_upper_below_1_05`

**Decision:** At least one screen gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.
