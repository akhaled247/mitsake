---
title: Max-score PROFILE compile-time opt-in diagnostic
audience: agent
agent_load: default
date: 2026-12-06
---

# Max-score PROFILE as Cargo feature `maxscore-profile`

Seedless diagnosis only. No official seed, no `benchmark.py` / paired harness, no default/champion change, no commit. TASK/RESEARCH_LOG/AGENT_CURRENT/seed ledger/preregistration not edited.

## Default gate (before diagnostic edits)

- `cargo test` in `mitsake/scrabble_native` with `PYO3_PYTHON`=venv and `PYTHONHOME`=CPython 3.13 base: **140 passed, 4 ignored**, 363.95s. First invocation without PYTHONHOME died on missing `encodings` (environment).
- `python -m maturin develop --release` (no extra features): installed `scrabble-engine-0.1.0`.
- Full pytest: **1630 passed, 1 skipped** in 785.48s, exit 0.
- Default API: `max_play_score_profiled` **absent**; `best_play_profiled` **present**.

## Implementation

Cargo feature `maxscore-profile`. New Rust API, PyO3 registration, tests, and `scan_line_inner::<true>` max-score path are `#[cfg(feature = "maxscore-profile")]`. Ordinary `generate_plays_max_score` is unchanged. Diagnostic copies uncached flow: `anchors(board)`, HashSet conversion, per-lane `Vec` collect, then PROFILE `scan_line_inner`. No `MovegenBoardContext` / cache consult. Setup vs walk exclusive; nested (a)(b)(c) labeled nested. Reports `movegen_context_cache_enabled`. Worker cache disabled via source text of official `scope.spawn` bodies.

Python: `native_max_play_score_profiled` in `native_bridge.py` (raises if extension lacks the symbol). Runner `scripts/profile_generate_plays_max_score_opening.py`. Focused tests `tests/test_maxscore_profile.py`. Pre-existing best-play profiler preserved.

## Opt-in validation

- `cargo test --features maxscore-profile maxscore_profile`: **3 passed**.
- `maturin develop --release --features maxscore-profile`: API **present**.
- `pytest tests/test_maxscore_profile.py`: **1 passed, 1 skipped** (hide-on-default skipped).
- Seedless script exit 0, exact parity:
  - sample_opening: max_score **24**, count **924**; setup 19400 ns, walk 1731200 ns; nested a/b/c 722600 / 488800 / 519800 ns; visits 6480.
  - after_one_greedy: **29** / **406**; setup 20900 ns, walk 1179800 ns; nested 247000 / 189300 / 743500 ns; visits 8924.
  - empty_board_AEINRST: **66** / **2392**; setup 16900 ns, walk 3868800 ns; nested 1671100 / 1059400 / 1138300 ns; visits 12560.
  - cache flag false on all calls; worker source 5 spawn hits, no `MovegenContextCacheGuard` in those bodies.

Timings are instrumented; not a throughput claim.

## Final installed build

`maturin develop --release` without the feature. `max_play_score_profiled` **absent**; `best_play_profiled` **present**. Workspace runtime matches production source.

Next unused official seed remains **20299015** (unreserved). Search-root-exchanges stays FAIL/REVERTED. No candidate authorized.
