# M951 calibrated walk-split uncertainty (recompute)

Analysis only. No engine rerun. No source change. No Moves/Sec, Win Rate, or strength claims.

Input JSON: `C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\session_checkpoints\2026-12-07-m951-bestplay-walk-split-calibrated.json`
Companion checkpoint (protocol context only): `C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\session_checkpoints\2026-12-07-m951-bestplay-walk-split-calibrated.md`

## Protocol recap (cited from JSON, not re-measured)

- `integrity.protocol_status`: **PASS**
- `integrity.split_status`: **FAIL**
- `integrity.attribution_verdict`: `ATTRIBUTION_NO_GO_PROTOCOL_PASS`
- Reason string: best_parity=1600/1600; count_parity=1600/1600; ordinary_matches_warmup=1600/1600; phases_twice=20/20; ops_stable=20/20; split_trustworthy=0/1600; overshoot_calls=1600/1600; venv_unchanged=True; calibrated_pooled_exceeds_remaining_positions=0/20 (diagnostic)
- Design: 20 frozen M951 mid-bag positions, 80 consecutive ordinary/profiled pairs each, 1600 profiled calls, `sample_period=32`.
- Exclusive timed categories: occupied_child_lookup, empty_cell_process, terminal_record_prologue.
- `placed_stack_sampled_ops` is count-only (rack mutation groups), not a timed exclusive category.

## Methods

Uncalibrated pooled for a category over call set S: `(sum sampled_ns / sum sampled_ops) * sum total_ops` (0 if sampled_ops sum is 0).

Calibration `raw_i = sampled_ns_i - oh_i * pairs_i`.

1. **Per-call clamp (method 1)**: `clamped_i = max(0, raw_i)`, then pool. Matches JSON `calibrated_pooled_exclusive_estimate_ns`. Biased high if negatives exist.
2. **Aggregate-before-clamp (method 2, primary)**: `raw_sum = sum raw_i`, `clamped_sum = max(0, raw_sum)`, then pool. Clamp only the category aggregate.

On a single call the two methods coincide for one category. They differ at position/cohort/phase aggregates.

Ratio = exclusive_sum / remaining_sum. Residual = remaining_sum − exclusive_sum. Residual fraction = residual / remaining_sum.

### Bootstrap

- Primary scheme: `position-and-phase stratified nonparametric bootstrap`
- Seed: 20261207; replicates: 5000
- Secondary: position-block, seed 20261208

Treat the 20 positions and 32 sample phases as strata. For each replicate, independently for every (position_index, walk_split_sample_phase) cell, resample with replacement the calls in that cell, keeping the original cell size (2 or 3). Concatenate all cells. This preserves the position mix and the 32-phase coverage of the original design. Recompute cohort totals for remaining, uncalibrated exclusive, method1 exclusive, method2 exclusive, ratios, residuals, and per-category method2 estimates. Percentile interval: 2.5th and 97.5th percentiles of the 5000 replicate statistics. Do not resample positions as a block for the primary CI (that would be a different scheme). As a SECONDARY sensitivity, also run 5000 replicates of a position-block bootstrap (resample 20 positions with replacement, taking all 80 calls of each drawn position) with the same seed offset +1 (20261208), and report it separately labeled as between-position heterogeneity, not measurement noise within the frozen cohort.

## A) Verification vs JSON

- Checks: 32; mismatches: 0; all_match: **True**
- Phase identity: `JSON phase_rotation.call_index_mod_32_matches_reported_phase refers to global_profiled_call_index % 32 == walk_split_sample_phase (0 deviations). call_index_in_position % 32 does not match phase on odd positions because the 80-call blocks continue the global 32-phase cadence (offset 16).`
- `call_index_in_position % 32 != phase` on 800/1600 calls (not a JSON method-1 fail).

| Check | computed | recorded | abs Δ | rel Δ | match |
| --- | ---: | ---: | ---: | ---: | --- |
| n_calls | 1600 | 1600 | 0 | 0 | True |
| remaining_traversal_ns_sum | 5.1039e+09 | 5.1039e+09 | 0 | 0 | True |
| uncalibrated_pooled_exclusive_estimate_ns | 1.1622e+10 | 1.1622e+10 | 0 | 0 | True |
| calibrated_pooled_exclusive_estimate_ns_method1 | 2.5392e+09 | 2.5392e+09 | 0 | 0 | True |
| occupied_child_lookup.sampled_ns | 2.1998e+07 | 2.1998e+07 | 0 | 0 | True |
| occupied_child_lookup.sampled_ops | 3.5084e+05 | 3.5084e+05 | 0 | 0 | True |
| occupied_child_lookup.timer_pairs | 3.5084e+05 | 3.5084e+05 | 0 | 0 | True |
| occupied_child_lookup.uncalibrated_pooled | 7.0391e+08 | 7.0391e+08 | 0 | 0 | True |
| occupied_child_lookup.method1_pooled | 1.7189e+08 | 1.7189e+08 | 0 | 0 | True |
| occupied_child_lookup.method1_negative_calls | 120 | 120 | 0 | 0 | True |
| occupied_child_lookup.method1_negative_raw_sum_ns | -3.2429e+05 | -3.2429e+05 | 0 | 0 | True |
| occupied_child_lookup.method1_clamped_sum_ns | 5.3718e+06 | 5.3718e+06 | 0 | 0 | True |
| occupied_child_lookup.method2_raw_sum_ns | 5.0475e+06 | 5.0475e+06 | 0 | 0 | True |
| empty_cell_process.sampled_ns | 2.1445e+08 | 2.1445e+08 | 0 | 0 | True |
| empty_cell_process.sampled_ops | 1.6676e+06 | 1.6676e+06 | 0 | 0 | True |
| empty_cell_process.timer_pairs | 3.604e+06 | 3.604e+06 | 0 | 0 | True |
| empty_cell_process.uncalibrated_pooled | 6.8624e+09 | 6.8624e+09 | 0 | 0 | True |
| empty_cell_process.method1_pooled | 1.3933e+09 | 1.3933e+09 | 0 | 0 | True |
| empty_cell_process.method1_negative_calls | 36 | 36 | 0 | 0 | True |
| empty_cell_process.method1_negative_raw_sum_ns | -2.7273e+06 | -2.7273e+06 | 0 | 0 | True |
| empty_cell_process.method1_clamped_sum_ns | 4.354e+07 | 4.354e+07 | 0 | 0 | True |
| empty_cell_process.method2_raw_sum_ns | 4.0813e+07 | 4.0813e+07 | 0 | 0 | True |
| terminal_record_prologue.sampled_ns | 1.2673e+08 | 1.2673e+08 | 0 | 0 | True |
| terminal_record_prologue.sampled_ops | 2.0318e+06 | 2.0318e+06 | 0 | 0 | True |
| terminal_record_prologue.timer_pairs | 2.0318e+06 | 2.0318e+06 | 0 | 0 | True |
| terminal_record_prologue.uncalibrated_pooled | 4.0553e+09 | 4.0553e+09 | 0 | 0 | True |
| terminal_record_prologue.method1_pooled | 9.7403e+08 | 9.7403e+08 | 0 | 0 | True |
| terminal_record_prologue.method1_negative_calls | 47 | 47 | 0 | 0 | True |
| terminal_record_prologue.method1_negative_raw_sum_ns | -1.6051e+06 | -1.6051e+06 | 0 | 0 | True |
| terminal_record_prologue.method1_clamped_sum_ns | 3.0438e+07 | 3.0438e+07 | 0 | 0 | True |
| terminal_record_prologue.method2_raw_sum_ns | 2.8833e+07 | 2.8833e+07 | 0 | 0 | True |
| global_profiled_call_index_mod_32_matches_phase | 1 | 1 | 0 | 0 | True |

## B) Cohort (n=1600)

Parent remaining sum: **5.1039e+09 ns**.
placed_stack_sampled_ops sum (context only): 3.9411e+06.

| Estimator | exclusive ns | ratio vs remaining | residual ns | residual fraction |
| --- | ---: | ---: | ---: | ---: |
| uncalibrated | 1.1622e+10 | 2.277 | -6.5177e+09 | -1.277 |
| method1 | 2.5392e+09 | 0.4975 | 2.5647e+09 | 0.5025 |
| method2 | 2.3902e+09 | 0.46831 | 2.7137e+09 | 0.53169 |

Cohort exclusive totals with primary 95% CI (position-and-phase stratified):

| Quantity | point | 95% CI |
| --- | ---: | --- |
| remaining ns | 5.1039e+09 | [5.0551e+09, 5.1526e+09] |
| uncalibrated exclusive ns | 1.1622e+10 | [1.1568e+10, 1.1675e+10] |
| method1 exclusive ns | 2.5392e+09 | [2.4769e+09, 2.5994e+09] |
| method2 exclusive ns | 2.3902e+09 | [2.2514e+09, 2.5095e+09] |
| uncalibrated ratio | 2.277 | [2.2625, 2.2919] |
| method1 ratio | 0.4975 | [0.48738, 0.50739] |
| method2 ratio | 0.46831 | [0.44221, 0.49085] |
| method2 residual fraction | 0.53169 | [0.50915, 0.55779] |

### Per category

| Category | uncal ns | method1 ns | method2 ns | m1−m2 ns | neg calls | neg raw sum ns | m2 raw_sum < 0 | m2 frac vs remaining (CI) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| occupied_child_lookup | 7.0391e+08 | 1.7189e+08 | 1.6151e+08 | 1.0377e+07 | 120 | -3.2429e+05 | False | 0.031645 [0.029527, 0.033555] |
| empty_cell_process | 6.8624e+09 | 1.3933e+09 | 1.306e+09 | 8.7273e+07 | 36 | -2.7273e+06 | False | 0.25589 [0.24028, 0.26939] |
| terminal_record_prologue | 4.0553e+09 | 9.7403e+08 | 9.2267e+08 | 5.1363e+07 | 47 | -1.6051e+06 | False | 0.18078 [0.17143, 0.18906] |

Method1 − method2 exclusive total (clamp bias): **1.4901e+08 ns**.
Calls with any category `raw_i < 0`: 142/1600.
`split_trustworthy` true: 0/1600.
Overshoot calls (JSON `split_overshoot_ns > 0`): 1600/1600.
Overshoot calls (per-call uncalibrated exclusive > remaining): 1600/1600.

32-phase coverage: unique=32, missing=[], min_count=50, max_count=50, covers_0_31=True.
Repeatability: `positions_ops_stable` JSON=20; recomputed ops_stable positions=20/20; positions with any `split_trustworthy` true=0/20.
Within-position CV remaining (median across positions): 0.14157; CV uncalibrated exclusive (median): 0.10845.

## C) Per position

| pos | seed | remaining ns | uncal ratio | m1 ratio | m2 ratio | m1−m2 ns | any-neg calls | ops_stable | all_32×2 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 0 | 20298091 | 5.8982e+08 | 2.5779 | 0.52338 | 0.52115 | 1.3165e+06 | 1/80 | True | True |
| 1 | 20298092 | 1.6302e+08 | 2.4874 | 0.49219 | 0.47568 | 2.6906e+06 | 3/80 | True | True |
| 2 | 20298093 | 1.2485e+09 | 2.316 | 0.41408 | 0.38229 | 3.968e+07 | 2/80 | True | True |
| 3 | 20298094 | 6.8524e+07 | 2.6557 | 0.56777 | 0.50065 | 4.5995e+06 | 5/80 | True | True |
| 4 | 20298095 | 1.45e+08 | 2.4927 | 0.52165 | 0.50944 | 1.7702e+06 | 2/80 | True | True |
| 5 | 20298096 | 1.0564e+08 | 2.458 | 0.5299 | 0.52961 | 31115 | 3/80 | True | True |
| 6 | 20298097 | 1.4529e+08 | 1.9613 | 0.59529 | 0.53108 | 9.3297e+06 | 2/80 | True | True |
| 7 | 20298098 | 1.2838e+08 | 2.6099 | 0.46409 | 0.43073 | 4.2817e+06 | 6/80 | True | True |
| 8 | 20298099 | 8.6152e+07 | 2.4146 | 0.53588 | 0.43779 | 8.4507e+06 | 8/80 | True | True |
| 9 | 20298100 | 3.8456e+07 | 1.9462 | 0.64158 | 0.64108 | 19372 | 6/80 | True | True |
| 10 | 20298101 | 1.0413e+07 | 2.9384 | 0.51057 | 0.4709 | 4.1312e+05 | 33/80 | True | True |
| 11 | 20298102 | 1.4733e+07 | 2.727 | 0.56375 | 0.53441 | 4.3226e+05 | 24/80 | True | True |
| 12 | 20298103 | 4.8348e+07 | 2.3757 | 0.5686 | 0.56205 | 3.166e+05 | 7/80 | True | True |
| 13 | 20298104 | 2.2459e+07 | 2.4511 | 0.55402 | 0.39893 | 3.4831e+06 | 13/80 | True | True |
| 14 | 20298105 | 9.7894e+08 | 2.3524 | 0.47032 | 0.44777 | 2.2075e+07 | 4/80 | True | True |
| 15 | 20298106 | 1.2776e+08 | 2.3037 | 0.57323 | 0.5696 | 4.6416e+05 | 5/80 | True | True |
| 16 | 20298107 | 6.6963e+07 | 1.7837 | 0.66644 | 0.66305 | 2.2737e+05 | 3/80 | True | True |
| 17 | 20298108 | 4.883e+07 | 1.7039 | 0.69562 | 0.69082 | 2.3448e+05 | 5/80 | True | True |
| 18 | 20298109 | 3.8576e+07 | 2.3217 | 0.5736 | 0.57097 | 1.0172e+05 | 9/80 | True | True |
| 19 | 20298110 | 1.0281e+09 | 1.9142 | 0.54269 | 0.49494 | 4.9097e+07 | 1/80 | True | True |

### G) Within-position repeatability (80 repeats)

| pos | rem IQR/median | m2-unclamped-scaled IQR/median | clamped-call exclusive IQR/median | any-neg calls |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0.13234 | 0.42714 | 0.42714 | 1 |
| 1 | 0.074571 | 0.38869 | 0.38869 | 3 |
| 2 | 0.099628 | 0.30424 | 0.30424 | 2 |
| 3 | 0.065953 | 0.27992 | 0.28119 | 5 |
| 4 | 0.13749 | 0.52998 | 0.52998 | 2 |
| 5 | 0.074497 | 0.2986 | 0.2986 | 3 |
| 6 | 0.047919 | 0.23402 | 0.23402 | 2 |
| 7 | 0.080695 | 0.38147 | 0.38147 | 6 |
| 8 | 0.037872 | 0.34292 | 0.34518 | 8 |
| 9 | 0.059456 | 0.36525 | 0.36616 | 6 |
| 10 | 0.08454 | 0.71379 | 0.63184 | 33 |
| 11 | 0.11676 | 0.42794 | 0.40478 | 24 |
| 12 | 0.084347 | 0.32847 | 0.32346 | 7 |
| 13 | 0.096883 | 0.39834 | 0.39462 | 13 |
| 14 | 0.096095 | 0.30219 | 0.30219 | 4 |
| 15 | 0.07817 | 0.29547 | 0.29547 | 5 |
| 16 | 0.048511 | 0.23874 | 0.23874 | 3 |
| 17 | 0.093556 | 0.25274 | 0.24758 | 5 |
| 18 | 0.042525 | 0.27908 | 0.27992 | 9 |
| 19 | 0.25209 | 0.55234 | 0.55234 | 1 |

## D) Phase-stratified cohort (50 calls/phase)

Global phase counts are balanced at 50 even when a position has 2 vs 3 repeats of a phase.

| phase | remaining ns | uncal ratio | m1 ratio | m2 ratio | m2 residual frac | neg calls |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1.6515e+08 | 2.3092 | 0.47832 | 0.47735 | 0.52265 | 4 |
| 1 | 1.7035e+08 | 2.2912 | 0.50387 | 0.50146 | 0.49854 | 5 |
| 2 | 1.6597e+08 | 2.2899 | 0.49144 | 0.49141 | 0.50859 | 4 |
| 3 | 1.6077e+08 | 2.3719 | 0.49593 | 0.4933 | 0.5067 | 4 |
| 4 | 1.65e+08 | 2.3199 | 0.47095 | 0.47087 | 0.52913 | 3 |
| 5 | 1.7889e+08 | 2.2417 | 0.56434 | 0.56342 | 0.43658 | 5 |
| 6 | 1.7145e+08 | 2.2844 | 0.51274 | 0.45817 | 0.54183 | 6 |
| 7 | 1.6774e+08 | 2.3174 | 0.51621 | 0.466 | 0.534 | 5 |
| 8 | 1.7095e+08 | 2.3513 | 0.46165 | 0.43532 | 0.56468 | 8 |
| 9 | 1.699e+08 | 2.3151 | 0.52512 | 0.52287 | 0.47713 | 5 |
| 10 | 1.7003e+08 | 2.2923 | 0.50338 | 0.5033 | 0.4967 | 5 |
| 11 | 1.6473e+08 | 2.3264 | 0.51033 | 0.51019 | 0.48981 | 5 |
| 12 | 1.6716e+08 | 2.322 | 0.48876 | 0.48038 | 0.51962 | 5 |
| 13 | 1.6919e+08 | 2.3194 | 0.5096 | 0.50848 | 0.49152 | 2 |
| 14 | 1.8142e+08 | 2.181 | 0.54211 | 0.54032 | 0.45968 | 5 |
| 15 | 1.754e+08 | 2.2331 | 0.42275 | 0.31752 | 0.68248 | 8 |
| 16 | 1.5229e+08 | 2.224 | 0.52015 | 0.48794 | 0.51206 | 7 |
| 17 | 1.5324e+08 | 2.2277 | 0.49054 | 0.48154 | 0.51846 | 3 |
| 18 | 1.5421e+08 | 2.2062 | 0.50749 | 0.47774 | 0.52226 | 5 |
| 19 | 1.4986e+08 | 2.2159 | 0.44308 | 0.11538 | 0.88462 | 5 |
| 20 | 1.434e+08 | 2.3346 | 0.51289 | 0.51132 | 0.48868 | 5 |
| 21 | 1.4731e+08 | 2.2633 | 0.47575 | 0.47571 | 0.52429 | 1 |
| 22 | 1.5549e+08 | 2.2292 | 0.45374 | 0.3131 | 0.6869 | 5 |
| 23 | 1.4593e+08 | 2.2782 | 0.51065 | 0.51053 | 0.48947 | 3 |
| 24 | 1.4643e+08 | 2.2804 | 0.47764 | 0.47664 | 0.52336 | 4 |
| 25 | 1.4955e+08 | 2.2703 | 0.57343 | 0.5734 | 0.4266 | 2 |
| 26 | 1.4798e+08 | 2.2625 | 0.50712 | 0.50697 | 0.49303 | 1 |
| 27 | 1.5035e+08 | 2.2454 | 0.4672 | 0.34641 | 0.65359 | 4 |
| 28 | 1.4581e+08 | 2.2612 | 0.43774 | 0.43153 | 0.56847 | 3 |
| 29 | 1.4682e+08 | 2.2908 | 0.54227 | 0.52654 | 0.47346 | 3 |
| 30 | 1.5517e+08 | 2.208 | 0.50617 | 0.49907 | 0.50093 | 7 |
| 31 | 1.4596e+08 | 2.2884 | 0.48648 | 0.48633 | 0.51367 | 5 |

## E) Per-position × phase (compact)

Cells=640. method2 ratio vs remaining: min=0, median=0.52446, max=2.215. uncalibrated ratio: min=1.3271, median=2.379, max=4.0813. Method2 cell max > 1 means some (position, phase) cells still overshoot remaining after aggregate-before-clamp.

## F) Bootstrap 95% CI — secondary position-block (heterogeneity, not within-cohort noise)

| Quantity | p2.5 | p50 | p97.5 |
| --- | ---: | ---: | ---: |
| remaining ns | 2.2077e+09 | 4.9984e+09 | 8.6028e+09 |
| uncalibrated exclusive ns | 5.1695e+09 | 1.1379e+10 | 1.9356e+10 |
| method1 exclusive ns | 1.179e+09 | 2.4832e+09 | 4.1661e+09 |
| method2 exclusive ns | 1.1268e+09 | 2.3456e+09 | 3.9067e+09 |
| uncalibrated ratio | 2.1034 | 2.2849 | 2.4441 |
| method1 ratio | 0.45821 | 0.5004 | 0.55053 |
| method2 ratio | 0.42835 | 0.47125 | 0.52372 |
| method2 residual fraction | 0.47628 | 0.52875 | 0.57165 |
| method2 occupied_child_lookup ns | 5.2841e+07 | 1.5468e+08 | 3.0341e+08 |
| method2 occupied_child_lookup frac vs remaining | 0.022098 | 0.031041 | 0.041676 |
| method2 empty_cell_process ns | 5.6528e+08 | 1.2818e+09 | 2.1888e+09 |
| method2 empty_cell_process frac vs remaining | 0.2408 | 0.25512 | 0.27851 |
| method2 terminal_record_prologue ns | 4.8778e+08 | 9.0734e+08 | 1.4442e+09 |
| method2 terminal_record_prologue frac vs remaining | 0.14955 | 0.18241 | 0.23117 |

Position-block intervals are wider where positions differ. They are **not** the primary measurement-noise CI.

## Negatives / bias / residual

Cancelled mass is `sum of raw_i` over calls with `raw_i < 0` (method1 discards this mass by clamping each call).

- occupied_child_lookup: negative_calls=120, negative_raw_sum_ns=-3.2429e+05, method1_clamped_sum=5.3718e+06 ns, method2_raw_sum=5.0475e+06 ns, aggregate_was_negative=False.
- empty_cell_process: negative_calls=36, negative_raw_sum_ns=-2.7273e+06, method1_clamped_sum=4.354e+07 ns, method2_raw_sum=4.0813e+07 ns, aggregate_was_negative=False.
- terminal_record_prologue: negative_calls=47, negative_raw_sum_ns=-1.6051e+06, method1_clamped_sum=3.0438e+07 ns, method2_raw_sum=2.8833e+07 ns, aggregate_was_negative=False.

## Verdict

**ATTRIBUTION_NO_GO**

ATTRIBUTION_NO_GO / not a usable established split. Protocol parity passed, but uncalibrated exclusive overshoots remaining on 1600/1600 calls, split_trustworthy is 0/1600, and calibrated shares depend on Instant-pair subtraction plus (for method1) per-call clamping of negatives. Method2 still does not license category attribution. Method2 is a useful diagnostic bound on the three timed categories only with caveats: Instant-pair overhead may not equal in-walk pair cost; empty-cell timer_segments differ from sampled ops; placed_stack is untimed; calibration can overcorrect; residual vs remaining is large; some position×phase cells still overshoot.

Reasons:
- protocol/parity PASS in JSON (cited, not re-run).
- uncalibrated exclusive systematically exceeds parent (ratio=2.27699, overshoot_calls=1600/1600).
- split_trustworthy true on 0/1600 uncalibrated buckets (hard integrity fail).
- method1 per-call clamp is biased high vs method2 by 1.49013e+08 ns because negative raw_i exist.
- method2 exclusive is below parent (ratio=0.468308, 95% CI [0.442205, 0.490853]).
- method2 residual fraction is 0.531692 (95% CI [0.509147, 0.557795]); unclassified remainder is large enough to swallow a share-attribution story.

Caveats: Instant-pair overhead is not shown to equal in-walk pair cost; empty-cell timer_segments vs sampled ops mismatch; placed_stack untimed; method1 clamp bias; calibration may overcorrect; residual fraction is unclassified time, not a named category.

method2_useful_diagnostic_bound: True
usable_established_split: False

