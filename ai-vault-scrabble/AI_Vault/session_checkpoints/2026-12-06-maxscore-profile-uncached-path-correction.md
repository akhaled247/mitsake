---
title: Max-score PROFILE uncached-path diagnostic — FAIL / REVERTED
audience: agent
agent_load: default
date: 2026-12-06
---

# Max-score PROFILE path correction (no seeds)

**Status: FAIL / REVERTED.** The diagnostic code described below was a temporary source snapshot and was removed after the full pytest gate failed. No profile run or profile metrics exist. No official seed, no `benchmark.py` / `paired_engine_benchmark.py`, no default/champion change, no commit.

## Code

`generate_plays_max_score_profiled` now matches uncached `generate_plays_max_score`: `anchors(board)`, HashSet conversion, per-lane `Vec` collect in the nested scan loop, then `scan_line_inner::<true>`. No `MovegenBoardContext::new`, no `lane_anchor_indexes`, no context cache. Setup Instant covers anchors+HashSet and each lane collect; walk Instant covers `scan_line_inner` only. Nested (a)(b)(c) remain inside walk. Native reports `movegen_context_cache_enabled`. Official worker source is checked as text only.

## Gates

- `cargo test` (scrabble_native): **142 passed / 4 ignored** (includes new `profiled_max_score_does_not_consult_context_cache`).
- `python -m maturin develop --release`: installed `scrabble_native-0.1.0`.
- Full pytest: **FAILED** `tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening` — `assert 0 > 0` on `baseline.last_stats.depth2_trials_full` (`rollout_depth_ms_cap=1200.0`; `reply_seconds=1.366...`). **1631 passed, 1 skipped.** Stopped before seedless diagnostic per stop-on-fail.

This pytest failure is the known opening depth-2 cap-budget assertion; PROFILE clocks are not on the SearchAgent path. Not a keep/revert court.

## Final disposition

Scoped rollback removed only the max-score PROFILE API, its PyO3/Python binding, runner, and focused parity test. Pre-existing best-play profiling and unrelated dirty work remain. The previous verified source state had cargo **140 passed / 4 ignored** and pytest **1630 passed / 1 skipped**. Do not use the temporary profile implementation or infer any throughput result from this attempt.
