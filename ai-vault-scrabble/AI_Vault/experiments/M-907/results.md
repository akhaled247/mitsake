# M907 results: paired sequential halving at 400 ms

Analysis date: 2026-12-01T02:00:54.138760+00:00
Valid paired clusters: 12 (48 complete games).

## Paired spread effect

Paired sequential-halving minus uniform: -1.4 points/game, 95% t CI [-61.0, 58.2], one-sided 95% lower -50.1.

## Absolute spread and time

| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |
|---|---:|---:|---:|---:|
| uniform_fixed12_400ms | -63.1 | -112.9 to -13.4 | 3082.5 | 5-0-19 |
| paired_halving_400ms | -64.5 | -104.0 to -25.1 | 3018.8 | 6-0-18 |

Paired sequential-halving/uniform thinking-time geometric ratio: 0.979; one-sided 95% upper 1.020.

## Screen gates

- PASS: `all_12_clusters_valid`
- FAIL: `paired_delta_mean_at_least_plus_10`
- FAIL: `paired_delta_one_sided_95_lower_above_zero`
- FAIL: `paired_halving_absolute_mean_at_least_plus_8`
- FAIL: `paired_halving_absolute_two_sided_95_ci_lower_above_zero`
- PASS: `thinking_time_one_sided_95_upper_below_1_05`

**Decision:** At least one screen gate failed; do not promote this package.
No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.

See `real_position_diagnosis.md` for a descriptive comparison of 65 identical matched states; 16 produced different selected move notations. This is within-sample mechanism evidence only, not an independent quality estimate.

The same report includes a post-hoc 256-world common-holdout evaluation of the two arms' selected moves on those 65 states. The fixed-evaluator mean difference was small (+0.225 utility for paired halving) and the disagreement states split 7 higher, 1 tied, and 8 lower. This remains descriptive and does not change the no-promotion decision.
