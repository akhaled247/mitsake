# M-382 same-state cost analysis — partial diagnostic signal

## Data and execution

M-382 used the preregistered timing-only procedure on 10 public states selected from the M-381 control trace after its M-310 audit. No hidden opponent rack, outcome, selected move, or move value was used. On each identical state, it ran uniform96, paired96, and paired144 with three measured repetitions per arm, balanced cyclic order, and one excluded warm-up per arm. All 11 frozen input hashes matched before timing. All three arms produced identical 12-root identities on every run; no calls capped or fell back.

## Measurement correction

The initial output field `rollout_ms` was populated from `SearchStats.rollout_elapsed_ms`. Source inspection shows that counter is full `_choose_impl` decision wall time from before root generation; it is **not** rollout-only time. In addition, `root_gen_ms` was populated from `SearchStats.root_gen_seconds`, which the Python bridge measures around the entire PyO3 call, including root generation, ranking, and candidate evaluation. Both stage labels are invalid and their ratios are not interpreted. The separately captured `total_decision_ms` (`SearchStats.wall_seconds`) is valid for these uniform-rack states.

## Valid timing observations

Ratios are computed within each fixed state from the median of three runs, then summarized across the 10 states. Percentile bootstrap intervals resample states, seed `3820001`.

| Measure | Median ratio | Descriptive 95% interval |
|---|---:|---:|
| Paired96 / uniform96 full decision time | 1.031 | [0.919, 1.231] |
| Paired144 / uniform96 full decision time | 1.450 | [1.115, 1.765] |

Within this small fixed-state set, paired96 and uniform96 had similar median full-decision time, while 144 calls increased it by about 45%. These are descriptive timing estimates from 10 development states, not general compute guarantees.

## Interpretation and next step

The same-state measurements support the expected mechanism that extra candidate-world calls consume more elapsed decision time. They do not explain why M-381's across-game full-decision ratio (1.346) was below the same-state paired144 median (1.450); policy-dependent state distributions, sampling variability, and limited state coverage remain plausible. M-381's registered 1.408 ratio is invalid because `mean_search_ms_per_decision` and the legacy `root_gen_seconds` overlap. M-381 also had one capped 143/144 decision, which independently prevents continuation.

Do not use this diagnostic to adjust moves or claim strength. Before a new strength screen, fix stage telemetry so root move generation, native search-call time, and full decision wall time are distinct nested measures. Use new held states for any confirmatory timing study, and preregister it separately. M-381 screen states and confirm seeds remain closed/retired.

Raw timings: `M-382_same_state_compute_results.json`. Protocol and hashes: `M-382_same_state_compute_decomposition_preregistration.md`, `.json`, and `M-382_same_state_compute_freeze.json`.
