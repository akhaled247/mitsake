# M951 paired timer-overhead calibration-transfer validation

## Scope

Independent check of whether back-to-back Instant-pair calibration predicts the extra
`remaining_traversal_ns` paid by timed walk-split sampling versus counts-only
`best_play_profiled(split_timers=false)`. Isolated release `maxscore-profile` wheel;
venv extension not installed. No source/docs/venv edits. No game, Macondo, benchmark,
official seed, Moves/Sec, or strength claim.

## Build / load

- Isolated `__file__`: `C:\Users\abdul\AppData\Local\Temp\m951_timer_overhead_val_20261207-144027\isolated_site\scrabble_native\__init__.py`
- Isolated `.pyd` SHA-256: `cbb648028d349a206612814a02f83ee03f864fae766a69d691c191daef70c807`
- Venv `.pyd` before: `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`
- Venv `.pyd` after: `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`
- Venv unchanged: **True**
- Wheel: `C:\Users\abdul\AppData\Local\Temp\m951_timer_overhead_val_20261207-144027\wheels\scrabble_engine-0.1.0-cp313-cp313-win_amd64.whl` SHA-256 `216e37e1f55210a94c72e7fcf19d98d872678cc646dd89be2a515a512b071d0a`
- PYO3_PYTHON: `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`
- PYTHONHOME: `C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0`
- PYTHONPATH in build env: `None` (must be unset)
- CARGO_TARGET_DIR: `C:\Users\abdul\AppData\Local\Temp\m951_timer_overhead_val_20261207-144027\cargo_target`

## Protocol

- Frozen M951 20-state mid-bag cohort; position-major; 1 ordinary `best_play` warmup/state.
- Then 80 matched pairs/state of the same `best_play_profiled` API:
  `split_timers=true` (timed) vs `false` (counts-only).
- Call-order blocks of 16 pairs: timed/untimed then untimed/timed, repeating.
  Within each position, pairs 0-15 timed-then-untimed, 16-31 untimed-then-timed, repeating every 16 pairs so each mode occupies both even and odd slots of the mod-32 phase counter and therefore all 32 phases. Pair-level AB/BA without this block would miss two residue classes.
- Predicted overhead per timed call: `calibration_ns * (occupied_sampled_ops + empty_timer_segments + terminal_sampled_ops)`
  using that call's `walk_split_timer_pair_overhead_ns`.
- Observed: `remaining_traversal_ns` timed minus counts-only on the matched pair.

## Integrity

- Protocol: **PASS** (`ok`)
- Pairs: **1600/1600**
- Best/count parity vs ordinary and between modes: **1600/1600** best, **1600/1600** count
- Op-count stable + equal between modes: **20/20** positions
- Timed all 32 phases: **20/20**; untimed: **20/20**
- Timed timers on / untimed timers off: **True** / **True**
- Untimed sampled ns all zero: **True**

## Cohort totals

- Timed walk: **7,036,277,400 ns**; untimed walk: **6,575,867,100 ns**
- Timed remaining: **4,975,355,300 ns**; untimed remaining: **4,503,505,600 ns**
- Observed remaining diff (timed − counts-only): **471,849,700 ns**
- Predicted clock-pair overhead: **289,092,525 ns**
- Ratio observed/predicted: **1.6321753736109226**
- Calibration ns mean/min/max: **48.269** / 28 / 230
- Clock pairs: occupied sampled **350,819** + empty segments **3,606,370** + terminal sampled **2,031,784** = **5,988,973**
- Action-count sums ordinary/timed/untimed: 20,985 / 1,678,800 / 1,678,800
- Recorded loop: **20.906 s**

## Uncertainty

- Pair bootstrap: n=1600 matched pairs, 10000 replicates, seed **202612071**.
- Resampling: paired nonparametric bootstrap: resample n pairs with replacement; LCG a=6364136223846793005, c=1, mod 2^64; index = u64 % n; percentile CI is linear-interpolated 2.5/97.5 of replicate statistics
- Cohort ratio point (sum obs / sum pred): **1.6321753736109226**; 95% CI **[1.4572924623087689, 1.8062826335439606]**
- Mean per-pair (obs−pred) ns: **114223.234375**; 95% CI **[81893.983921875, 146601.13315624997]**
- Mean per-pair ratio: **1.8135967850467407**; 95% CI **[1.6282209683798796, 2.0018368180048016]**
- Zero-predicted pairs: 0
- Position-cluster bootstrap (resample 20 position totals, seed 202612072): ratio **1.6321753736109226**; 95% CI **[1.524908905440174, 1.7706035633576054]**
- Position ratio min/max: **0.9302745950154877** / **2.9908713142814323**

## Per position

| pos | obs_diff_ns | pred_ns | ratio | ratio CI | all32 T/U | ops_stable | parity |
| ---:| ---:| ---:| ---:| --- | --- | --- | ---:|
| 0 | 69,682,900 | 38,986,409 | 1.787363899044921 | [1.3548, 2.2298] | True/True | True | 80/80 |
| 1 | 19,479,200 | 11,420,624 | 1.7056160854258051 | [1.2763, 2.1590] | True/True | True | 80/80 |
| 2 | 121,238,900 | 75,031,094 | 1.6158487573165334 | [1.2295, 1.9879] | True/True | True | 80/80 |
| 3 | 9,408,400 | 4,522,305 | 2.0804434906535496 | [1.6786, 2.5334] | True/True | True | 80/80 |
| 4 | 9,108,500 | 8,886,855 | 1.0249407692597663 | [0.2379, 1.7423] | True/True | True | 80/80 |
| 5 | 11,804,900 | 6,459,369 | 1.827562413604177 | [1.1514, 2.4735] | True/True | True | 80/80 |
| 6 | 11,789,200 | 6,140,712 | 1.9198425198902016 | [1.1287, 2.7665] | True/True | True | 80/80 |
| 7 | 13,174,000 | 8,751,534 | 1.5053360930780821 | [1.0145, 2.0210] | True/True | True | 80/80 |
| 8 | 7,692,100 | 5,326,026 | 1.444247549673997 | [0.2137, 2.3180] | True/True | True | 80/80 |
| 9 | 1,471,900 | 1,582,221 | 0.9302745950154877 | [-0.2442, 2.0386] | True/True | True | 80/80 |
| 10 | 1,608,600 | 803,833 | 2.0011619328890453 | [1.8303, 2.1919] | True/True | True | 80/80 |
| 11 | 2,079,100 | 1,003,028 | 2.0728234904708542 | [1.7014, 2.4280] | True/True | True | 80/80 |
| 12 | 8,301,600 | 2,775,646 | 2.9908713142814323 | [2.2316, 3.8038] | True/True | True | 80/80 |
| 13 | 1,865,200 | 1,368,706 | 1.3627470033739897 | [0.6805, 1.9270] | True/True | True | 80/80 |
| 14 | 93,516,200 | 56,936,546 | 1.6424635242186978 | [1.3225, 1.9540] | True/True | True | 80/80 |
| 15 | 13,903,000 | 6,822,564 | 2.037796933821361 | [1.0290, 3.3051] | True/True | True | 80/80 |
| 16 | 5,945,100 | 2,359,893 | 2.5192243885633796 | [1.1867, 3.8080] | True/True | True | 80/80 |
| 17 | 2,446,900 | 1,507,111 | 1.6235698631354956 | [0.4245, 2.7918] | True/True | True | 80/80 |
| 18 | 5,271,400 | 2,362,372 | 2.2314013203678336 | [1.3964, 3.0936] | True/True | True | 80/80 |
| 19 | 62,062,600 | 46,045,677 | 1.3478485721906097 | [0.9313, 1.7672] | True/True | True | 80/80 |

## Decision bound

This validates calibration *transfer* onto matched remaining-traversal differences.
It is not exclusive category attribution and not a keep/revert court.

Raw JSON: `C:\Users\abdul\AppData\Local\Temp\m951_timer_overhead_val_20261207-144027\timer_overhead_validation.json`

