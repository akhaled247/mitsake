---
title: Seedless max-score Python legal-plays path diagnostic
audience: agent
agent_load: default
date: 2026-12-06
---

# Python packing path on official max-score call (no seeds)

Script-only extension of `mitsake/scripts/profile_generate_plays_max_score_opening.py` plus focused report-field test. No Rust, Cargo, bridge API, harness, seed, or default change. No commit.

## Sequence

Timed profiled calls match `native_max_play_score`: `_rack_counts`, `pack_board_cells`, `pack_cross_masks`, then `max_play_score_profiled`. `perf_counter_ns` on each plus whole-call wall. Python `BoardGenContext` cleared before warmup. Native `MOVEGEN_CONTEXT_CACHE` stayed disabled. Nested native buckets labeled nested; not summed into parents. Ordinary `native_max_play_score` wall is an instrumentation-path check only.

## Focused opt-in pytest (feature extension)

`pytest tests/test_maxscore_profile.py`: **1 skipped, 2 passed** (default-hide skipped; opening parity + new report fields). No timing thresholds.

## Seedless script (3 warmup + 20 timed; ns integer means)

Parity exact on every profiled and ordinary call. `official_seed_used=false`. Worker source: 5 spawn hits, cache guard not constructed in those bodies.

| case | max/count | first python rack/cells/masks/pyo3/wall | timed-mean python same | timed-mean native setup/walk/total | nested a/b/c (timed mean) | ordinary vs profiled timed wall |
| --- | --- | --- | --- | --- | --- | --- |
| sample_opening | 24/924 | 3200/14100/456300/1445600/1921800 | 2290/13660/125725/1697695/1840595 | 13530/1630920/1646520 | 672640/456265/502015 visits 6480 | 1672640 vs 1840595 |
| after_one_greedy | 29/406 | 3100/17400/720500/1199100/1942000 | 1660/13565/114715/1033405/1164205 | 17270/986345/1006360 | 197515/188930/599900 visits 8924 | 1522735 vs 1164205 |
| empty_board_AEINRST | 66/2392 | 3400/15800/412400/3625800/4058800 | 2620/13940/121470/3842845/3982110 | 13515/3730600/3746225 | 1561100/1128880/1040620 visits 12560 | 3938885 vs 3982110 |

First-call `pack_cross_masks` is the visible cold Python cost (mask context). Warmed masks drop to ~115–126 µs. Not a throughput claim.

## Installed runtime after session

`maturin develop --release` without `maxscore-profile`. `max_play_score_profiled` **absent**; `best_play_profiled` **present**. Full suites not rerun.

Next unused official seed remains **20299015**.
