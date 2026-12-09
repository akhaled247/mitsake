---
title: M951 frozen TSC full-op (period=1) diagnostic replay
audience: agent
agent_load: default
date: 2026-12-07
---

# M951 frozen TSC full-op diagnostic replay

## Decision

**ATTRIBUTION_GO_PROTOCOL_PASS.** Protocol `PASS`; tick-split `PASS`. status=ok; timed=1600/1600; counts=1600/1600; best_parity_t=1600/1600; best_parity_c=1600/1600; ops_stable=20; period1=1600/1600; sampled_eq_total=1600/1600; kept=1600; dropped=0; trustworthy_kept=1600/1600; overshoot_kept=0; venv_unchanged=True; clock=['tsc']; unit=['tsc_ticks']; tsc_available=1600/1600; cpuid_rdtscp=True; migration_rejects=0; exclusive/walk_kept=0.47897148960334085; walk_ns_overhead_ratio=2.987419906655081; affinity_restored=True

## Protocol

- Frozen 20 M951 `independent_sampling` mid-bag public turns, seeds `20298091`–`20298110`, same loader as `2026-12-07-m951-tsc-replay.py`.
- Position-major: 1 ordinary `best_play` warmup then 80 matched pairs per position: TSC timed `best_play_profiled(split_clock='tsc', split_timers=true)` vs counts-only `best_play_profiled(split_timers=false)`.
- Pair order: blocks of 16, AB then BA repeating (timed-then-counts, then counts-then-timed).
- Isolated release `maxscore-profile` wheel under `%TEMP%`; venv `.pyd` not installed.
- Isolated `__file__`: `C:\Users\abdul\AppData\Local\Temp\m951_tsc_fullop_replay_20261207-160841\isolated_site\scrabble_native\__init__.py`
- Isolated `.pyd` SHA-256: `a1aee7975b7a64be95b43d68d09ef4835d07a2a279eb0b1ea39cbbcb85e50d82`
- Venv `.pyd` before/after: `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678` / `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678` unchanged **True**
- Old TSC artifacts preserved: `2026-12-07-m951-tsc-replay.md` exists **True**

## Affinity / CPUID

- PID: **31368**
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
- First timed call s: **0.03034609998576343**; projected loop s: **61.85679994523525**
- Recorded loop: **138.64635509997606 s**

## Parity / ops / period

- Best parity timed: **1600/1600**; counts-only: **1600/1600**
- Count parity timed: **1600**; counts-only: **1600**
- Warmup match timed/counts: **1600** / **1600**
- Op-count stable positions: **20** / finished
- Timed period==1: **True** (`1600/1600`)
- Timed sampled_ops==total_ops all categories: **True** (`1600/1600`)

## RDTSCP / AUX / dropped

- `walk_split_clock` unique (timed): `['tsc']`
- `walk_split_unit` unique (timed): `['tsc_ticks']`
- `walk_split_tsc_available` timed True: `1600/1600`
- TSC_AUX migration rejects sum: **0**; timed calls with rejects: **0**
- Timed walk_ticks==0: **0**
- Dropped from parent/category sum (reject>0 or walk_ticks==0): **0**
- Kept (reject==0 and walk_ticks>0): **1600**

## Category ticks vs walk ticks (kept timed calls only)

- Parent `walk_elapsed_ticks` sum: **63680210616**
- Exclusive sampled ticks sum: **30501005337** (ratio **0.47897148960334085**)
- Engine `walk_split_scaled_sum_ticks` sum: **30501005337**
- Residual ticks sum: **33179205279**; overshoot ticks sum: **0**
- `split_trustworthy_ticks` among kept: **1600**

| Category | Total ops | Sampled ops | Sampled ticks | Engine scaled sum |
| --- | ---: | ---: | ---: | ---: |
| occupied_child_lookup | 11,226,400 | 11,226,400 | 1,866,219,003 | 1,866,219,003 |
| empty_cell_process | 53,364,000 | 53,364,000 | 14,836,201,281 | 14,836,201,281 |
| terminal_record_prologue | 65,017,200 | 65,017,200 | 13,798,585,053 | 13,798,585,053 |

## Matched timed vs counts-only walk_elapsed_ns

- Timed walk_elapsed_ns sum: **19333355300**
- Counts-only walk_elapsed_ns sum: **6471589500**
- Overhead (timed−counts) sum ns: **12861765800**
- Overhead ratio timed/counts: **2.987419906655081**

## Uncertainty

- Primary kept exclusive/walk: position-stratified nonparametric bootstrap, 5000 replicates, seed **202612071**.
- Exclusive/walk point: **0.47897148960334085**; 95% CI **[0.4782785275922962, 0.4797096909882164]**
- Residual fraction point: **0.5210285103966591**; 95% CI **[0.5202903090117836, 0.5217214724077037]**
- Secondary position-block bootstrap seed **202612072**: ratio 95% CI **[0.4623877441033637, 0.5031944918337689]**
- Walk-ns overhead ratio point: **2.987419906655081**; pair-bootstrap 95% CI **[2.9458918749203113, 3.0280937491120516]**

## Per position

| pos | seed | kept | dropped | exclusive/walk | walk_ns overhead ratio | ops_stable | parity T/C | rejects |
| ---:| ---:| ---:| ---:| ---:| ---:| --- | --- | ---:|
| 0 | 20298091 | 80/80 | 0 | 0.44544102456115164 | 3.652737724648129 | True | 80/80 | 0 |
| 1 | 20298092 | 80/80 | 0 | 0.4694884363988154 | 3.1198565785853867 | True | 80/80 | 0 |
| 2 | 20298093 | 80/80 | 0 | 0.4562380320325511 | 3.555425149954075 | True | 80/80 | 0 |
| 3 | 20298094 | 80/80 | 0 | 0.44825296618470534 | 3.474291466257698 | True | 80/80 | 0 |
| 4 | 20298095 | 80/80 | 0 | 0.4564560125067375 | 3.3557426111709825 | True | 80/80 | 0 |
| 5 | 20298096 | 80/80 | 0 | 0.4635351131666649 | 3.0943879738693973 | True | 80/80 | 0 |
| 6 | 20298097 | 80/80 | 0 | 0.5709992828519673 | 1.9396308126107578 | True | 80/80 | 0 |
| 7 | 20298098 | 80/80 | 0 | 0.4408058061575908 | 3.5496513491982835 | True | 80/80 | 0 |
| 8 | 20298099 | 80/80 | 0 | 0.4898354458418614 | 2.764993210301845 | True | 80/80 | 0 |
| 9 | 20298100 | 80/80 | 0 | 0.5778994519113686 | 1.9321661645690833 | True | 80/80 | 0 |
| 10 | 20298101 | 80/80 | 0 | 0.3968225140632862 | 4.7084410074439775 | True | 80/80 | 0 |
| 11 | 20298102 | 80/80 | 0 | 0.4278218422982596 | 3.713943319459384 | True | 80/80 | 0 |
| 12 | 20298103 | 80/80 | 0 | 0.48865810186412106 | 2.6990235619368343 | True | 80/80 | 0 |
| 13 | 20298104 | 80/80 | 0 | 0.4729662214222936 | 2.8225785059729622 | True | 80/80 | 0 |
| 14 | 20298105 | 80/80 | 0 | 0.4714425939216446 | 3.0327954141563174 | True | 80/80 | 0 |
| 15 | 20298106 | 80/80 | 0 | 0.5193051737792806 | 2.4459572439780874 | True | 80/80 | 0 |
| 16 | 20298107 | 80/80 | 0 | 0.6561724912932763 | 1.513768548559372 | True | 80/80 | 0 |
| 17 | 20298108 | 80/80 | 0 | 0.6605121081457058 | 1.4863510033165959 | True | 80/80 | 0 |
| 18 | 20298109 | 80/80 | 0 | 0.505551995401563 | 2.513193180964451 | True | 80/80 | 0 |
| 19 | 20298110 | 80/80 | 0 | 0.5167410993052026 | 2.519672515187081 | True | 80/80 | 0 |

## Scope

- Diagnostic only. No game, Macondo, benchmark, official seed, Moves/Sec, Win Rate, or default change.
- Raw JSON: `2026-12-07-m951-tsc-fullop-replay.json`. Harness: `2026-12-07-m951-tsc-fullop-replay.py`. Prior sampled TSC replay preserved.
