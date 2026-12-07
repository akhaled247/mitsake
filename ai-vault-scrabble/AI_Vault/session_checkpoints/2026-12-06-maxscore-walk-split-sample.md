---
title: Seedless max-score walk residual sample split
audience: agent
agent_load: default
date: 2026-12-06
---

# Sampled nested-of-(c) walk split (not exclusive shares)

Cargo feature `maxscore-profile` only. Default `scan_line_inner::<false, false>` unchanged. Best-play profiler stays `::<true, false>`. No seeds, harness, Macondo, or commit.

## Method

Deterministic per-category sample: op N is timed iff `N % 32 == 0` (first sample at 32). Scale `sampled_ns * ops / sampled_ops`. Occupied times `cell_letter`+`trie.child` excluding recursion. Empty times mask/coord/edges/rack/blank with clocks paused across `walk`. Terminal times `is_terminal`/`next_empty`/`record` minus nested (a)(b). Residual = nested (c) minus scaled (1)+(2)+(3). `walk_split_trustworthy` is false on overshoot.

## Validation

- `cargo test --features maxscore-profile maxscore_profile`: **3 passed**.
- `maturin develop --release --features maxscore-profile`.
- `pytest tests/test_maxscore_profile.py`: **1 skipped, 2 passed**.
- Seedless script `--only after_one_greedy`, 3 warmup + 20 timed, cache off, exact parity **29/406**, visits **8924**.

## After-one-greedy timed means (ns, integer)

Prior parent/nested (Python-path diagnostic): walk **986345**; nested a/b/c **197515 / 188930 / 599900**.

This run timed-mean native: setup **17430**, walk **1107265**, nested a/b/c **185180 / 178775 / 743310**. Ordinary `native_max_play_score` wall **1391300** vs profiled whole-call **1293280**. Ratios are instrumentation-path checks, not speed claims. Walk/prior-walk **1.122**; remaining/prior-remaining **1.239** (sampling Instants sit inside walk/(c)).

Exact counters (trustworthy): occupied ops **1257**, empty **7667**, terminal-check **8914**; occupied+empty **= 8924** visits.

Sampled clocks (not exclusive): occupied 39 samples, 2055 ns, scaled **66233**; empty 239 / 28255 / **906405**; terminal 278 / 21330 / **683940**. Scaled sum **1656579** vs nested (c) **743310**; residual **0**; overshoot **913269**; `walk_split_trustworthy` **false**. Per-sample means ~53 / 118 / 77 ns sit on timer grain, then ×32.

**Stop:** do not treat scaled (1)(2)(3) as a time split of residual (c). Counters are the usable result. Instant::now cannot resolve occupied lookup or empty/prologue work at this grain without dominating.

## Installed runtime after session

`maturin develop --release` without the feature. `max_play_score_profiled` **absent**; `best_play_profiled` **present**. Full suites not rerun.

Next unused official seed remains **20299015**.
