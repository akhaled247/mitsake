---
title: M951 frozen coarse scan-line TSC diagnostic replay
audience: agent
agent_load: default
date: 2026-12-07
---

# M951 frozen coarse scan-line TSC diagnostic replay

## Independent raw-data audit

The raw JSON and the calculations for integrity, tick totals, paired wall-time
ratio, bootstrap interval, regression coefficients, and preregistered gates were
independently rechecked. The conclusion remains **ATTRIBUTION_NO_GO**. Two
reporting limitations: `timed−counts` is **−740,309,000 ns** (the timed arm was
faster), so “overhead” below means a ratio-based perturbation check, not added
time; and although the preregistration requested cluster-bootstrap prediction
uncertainty, this report contains coefficient intervals and leave-one-position-
out scores, but no prediction intervals. The numeric regression gates still
fail on VIF, condition number, and category-slope signs, so this omission cannot
change the no-go decision. Counts-only records use Instant timing while line
records use TSC intervals; `walk_elapsed_ns` is the parent Instant measurement
in both arms. The diagnostic is retained as measurement evidence only.

## Decision

**ATTRIBUTION_NO_GO.** Protocol `PASS`; perturbation `FAIL`; regression `FAIL`. status=ok; timed=1600/1600; counts=1600/1600; best_parity_t=1600/1600; best_parity_c=1600/1600; ops_stable=20; line_id_stable=20; kept=1600; dropped=0; venv_unchanged=True; clock=['tsc_lines']; unit=['tsc_ticks']; tsc_available=1600/1600; cpuid_rdtscp=True; migration_rejects=0; line_aux_none=0; line/walk_kept=0.9988240670599029; walk_ns_overhead_ratio=0.8865862745782923; walk_ns_ci=[0.881615945451971, 0.891693948608363]; affinity_restored=True; regression_qualify=False

## Protocol

- Preregistration: `2026-12-07-m951-tsc-lines-preregistration.md`.
- Frozen 20 M951 `independent_sampling` mid-bag public turns, seeds `20298091`–`20298110`, same loader as `2026-12-07-m951-tsc-fullop-replay.py`.
- Position-major: 1 ordinary `best_play` warmup then 80 matched pairs per position: TSC line mode `best_play_profiled(split_clock='tsc_lines', split_timers=true)` vs counts-only `best_play_profiled(split_timers=false)`.
- Pair order: blocks of 16, AB then BA repeating (timed-then-counts, then counts-then-timed).
- Isolated release `maxscore-profile` wheel under `%TEMP%`; venv `.pyd` not installed.
- Isolated `__file__`: `C:\Users\abdul\AppData\Local\Temp\m951_tsc_lines_replay_20261207-163711\isolated_site\scrabble_native\__init__.py`
- Isolated `.pyd` SHA-256: `51d630655dedb8d8623e54b4af57a32f509e63d955f8e09095c483a24f2209f8`
- Venv `.pyd` before/after: `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678` / `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678` unchanged **True**
- Prior full-op TSC md preserved: `2026-12-07-m951-tsc-fullop-replay.md` exists **True**
- Prior sampled TSC md preserved: `2026-12-07-m951-tsc-replay.md` exists **True**

## Affinity / CPUID

- PID: **3380**
- Original process affinity: `0xffff` cpus `[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]`
- Selected pin: `0x1` logical CPU **0**
- After pin: `0x1`
- Restored: **True** to `0xffff`
- CPUID max extended leaf: `0x80000027`
- CPUID `0x80000001` EDX: `0x2fd3fbff` RDTSCP bit 27 **True**

## Stop / progress

- Status: **ok**
- Completed pairs: **1600/1600**
- Positions finished: **20/20**
- Stop reason: `complete`
- First timed call s: **0.007851199945434928**; projected loop s: **25.920159928500652**
- Recorded loop: **125.789231200004 s**

## Parity / ops / lines

- Best parity timed: **1600/1600**; counts-only: **1600/1600**
- Count parity timed: **1600**; counts-only: **1600**
- Warmup match timed/counts: **1600** / **1600**
- Op-count stable positions: **20** / finished
- Line identity stable positions: **20** / finished
- Timed clock==tsc_lines: **True**

## RDTSCP / AUX / dropped

- `walk_split_clock` unique (timed): `['tsc_lines']`
- `walk_split_unit` unique (timed): `['tsc_ticks']`
- `walk_split_tsc_available` timed True: `1600/1600`
- Engine `tsc_migration_rejected_intervals` sum: **0**; timed calls with engine rejects: **0**
- Line records with `elapsed_ticks=None` (AUX): **0**; calls with any None: **0**
- Timed walk_ticks==0: **0**
- Line-sum > parent: **0**
- Negative line counts: **0**
- Dropped from parent/line timing ratios: **0**
- Kept (positive parent, zero rejects, line-sum ≤ parent, nonnegative counts): **1600**

## Line ticks vs parent ticks (kept timed calls only)

- Parent `walk_elapsed_ticks` sum: **19061252760**
- Line-tick sum: **19038838005** (ratio **0.9988240670599029**)
- Residual parent−lines: **22414755**

## Matched timed vs counts-only walk_elapsed_ns

- Timed walk_elapsed_ns sum: **5787199000**
- Counts-only walk_elapsed_ns sum: **6527508000**
- Overhead (timed−counts) sum ns: **-740309000**
- Overhead ratio timed/counts: **0.8865862745782923**
- Paired bootstrap 95% CI (seed 20261209): **[0.881615945451971, 0.891693948608363]**
- Perturbation gate CI in [0.95, 1.05]: **FAIL**

## Regression (position × orientation × lane means)

- Aggregated rows: **541** from **20** positions
- Model: `line_ticks ~ intercept + orientation + occupied_ops + empty_ops + terminal_ops`
- Standardized design condition number: **190.38730983369** (need < 30.0)
- Max VIF (non-intercept): **8181.265357258799** (need < 10.0)
- In-sample R² / RMSE: **0.7846913136046703** / **375487.34686958924**
- Orientation-only in-sample R² / RMSE: **0.0012944257720369778** / **808692.2256740986**
- LOO R² / RMSE: **0.7702615320636519** / **387865.71421739255** (need R² ≥ 0.7)
- LOO orientation-only R² / RMSE: **-0.06756614672719663** / **836107.1318329498**
- LOO RMSE relative improvement: **0.536105243634154** (need ≥ 0.2)
- Residual mean/sd/min/max: **1.2098586052490911e-08** / **375834.8595278382** / **-1117859.5593522508** / **4015853.6999396016**
- Cluster bootstrap kept/requested: **5000**/5000; skipped singular **0**
- Regression qualify: **False**. Fail reasons: `['max_vif=8181.265357258799 (need <10.0)', 'std_cond=190.38730983369 (need <30.0)', 'category_slope_nonpositive', 'category_slope_ci_not_strictly_above_zero']`

| Coefficient | Point | Cluster 95% CI | VIF |
| --- | ---: | --- | ---: |
| intercept | 98641.7164490887 | [29417.702509139363, 188776.4070312772] | nan |
| orientation | -23454.01875546168 | [-82292.32112531173, 28144.575402091523] | 1.014945979270014 |
| occupied_ops | -5700.1121436182575 | [-7730.640418828149, -1663.5756261751105] | 340.1144905220797 |
| empty_ops | -5824.456423967321 | [-7836.996111950557, -1844.7412770065944] | 6422.471088768551 |
| terminal_ops | 5999.535583982491 | [2020.7829246910019, 8005.575618392793] | 8181.265357258799 |

## Uncertainty (perturbation)

- Walk-ns overhead ratio point: **0.8865862745782923**; pair-bootstrap 95% CI **[0.881615945451971, 0.891693948608363]**; n_boot **5000**; seed **20261209**.
- Position-cluster walk-ns ratio 95% CI: **[0.8693888931616446, 0.9012342723566815]**
- Kept line/walk ticks point: **0.9988240670599029**; position-cluster 95% CI **[0.9978981076030204, 0.9991435530433614]**

## Per position

| pos | seed | kept | dropped | line/walk | walk_ns ratio | ops_stable | line_id_stable | parity T/C | rejects |
| ---:| ---:| ---:| ---:| ---:| ---:| --- | --- | --- | ---:|
| 0 | 20298091 | 80/80 | 0 | 0.9992423841459445 | 0.886301843608283 | True | True | 80/80 | 0 |
| 1 | 20298092 | 80/80 | 0 | 0.9980683840716705 | 0.8550527130838611 | True | True | 80/80 | 0 |
| 2 | 20298093 | 80/80 | 0 | 0.999512635997407 | 0.9229345870656006 | True | True | 80/80 | 0 |
| 3 | 20298094 | 80/80 | 0 | 0.9960727892333269 | 0.8667538589615843 | True | True | 80/80 | 0 |
| 4 | 20298095 | 80/80 | 0 | 0.9978946786562685 | 0.8699600101959375 | True | True | 80/80 | 0 |
| 5 | 20298096 | 80/80 | 0 | 0.9974555677409999 | 0.8597969954539251 | True | True | 80/80 | 0 |
| 6 | 20298097 | 80/80 | 0 | 0.9984895426081677 | 0.8529218121371086 | True | True | 80/80 | 0 |
| 7 | 20298098 | 80/80 | 0 | 0.9977891238144029 | 0.8775272802809496 | True | True | 80/80 | 0 |
| 8 | 20298099 | 80/80 | 0 | 0.997562054645634 | 0.8767413369062477 | True | True | 80/80 | 0 |
| 9 | 20298100 | 80/80 | 0 | 0.995652809247426 | 0.846470539378682 | True | True | 80/80 | 0 |
| 10 | 20298101 | 80/80 | 0 | 0.9786092166612698 | 0.9507321436979143 | True | True | 80/80 | 0 |
| 11 | 20298102 | 80/80 | 0 | 0.9850084857025964 | 0.8995217777268693 | True | True | 80/80 | 0 |
| 12 | 20298103 | 80/80 | 0 | 0.9956839048255786 | 0.8703456094149207 | True | True | 80/80 | 0 |
| 13 | 20298104 | 80/80 | 0 | 0.9907634925050562 | 0.8839026830870873 | True | True | 80/80 | 0 |
| 14 | 20298105 | 80/80 | 0 | 0.9995422844149726 | 0.8793389383729037 | True | True | 80/80 | 0 |
| 15 | 20298106 | 80/80 | 0 | 0.9981675851040053 | 0.8438925854402117 | True | True | 80/80 | 0 |
| 16 | 20298107 | 80/80 | 0 | 0.9979261492212637 | 0.8745302540965987 | True | True | 80/80 | 0 |
| 17 | 20298108 | 80/80 | 0 | 0.9967840177759001 | 0.8541084357318828 | True | True | 80/80 | 0 |
| 18 | 20298109 | 80/80 | 0 | 0.9947580033923785 | 0.8923527617123043 | True | True | 80/80 | 0 |
| 19 | 20298110 | 80/80 | 0 | 0.9994961632598188 | 0.8881984022483095 | True | True | 80/80 | 0 |

## Rejected / dropped timed calls

- Count: **0**. Raw rows retained in JSON `timed_records` and `rejected_calls`.
- None.

## Scope

- Diagnostic only. No game, Macondo, benchmark, official seed, Moves/Sec, Win Rate, or default change.
- If protocol, perturbation, or regression fails: attribution **NO-GO**; do not tune the model or choose an optimization from these data.
- Raw JSON: `2026-12-07-m951-tsc-lines-replay.json`. Harness: `2026-12-07-m951-tsc-lines-replay.py`.
