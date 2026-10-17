# Session 50 — R1-P hot-path Rust (R1-14–R1-19)

**Date:** 2026-10-17  
**git:** `896c7711f0f990cf64e637022044fabd88dff810` (dirty)

## Done

- R1-14: PERF-0 attribution — `scripts/r1_14_perf0_attribution.py`, `R1-14_perf0_attribution_*.{json,md}` (python reply **~99%** crowded; rust reply **0%** post-wire)
- R1-15: `native_bridge` → `scrabble_native.search_choose`; Rust fixes: `TILE_LEAVE`, `cmp_play_rank` sort/tie order
- R1-16/17: rust one-shot choose; Option B exact endgame (Python `solve_exact`) unchanged
- R1-18: `moves._native_movegen_enabled()` + `match_eval` `movegen_backend=native` when `SCRABBLE_ENGINE=rust`
- R1-19: 40-game panel — **SC-PERF-1 miss** ratio **0.829** (2600.0 s / 3138.013 s baseline)

## Gates

- `cargo test` — 5 passed
- `maturin develop` — ok
- `python -m pytest --tb=line --override-ini addopts= -q` — **278 passed**, 1 skipped

## SC-PERF-1

- Target ≤ **0.50**; actual **0.829** — `R1-19_sc_perf_1_results.md`
- **No** `D-R1-1` promotion (R1-20 blocked)

`LOOP|status=HALTED|reason=sc_perf_1_blocked|initiative=R1-P|last_slice=R1-19|gate=pytest_PASS_278|sc_perf_1=MISS`
