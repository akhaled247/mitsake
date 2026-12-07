---
title: Paired native pre-screen preregistration — defer max-score move materialization
audience: agent
agent_load: optional
date: 2026-12-06
candidate: maxscore-deferred-materialization
proposed_paired_base_seed: 20298715
proposed_paired_games: 40
proposed_paired_range: 20298715-20298754
proposed_root_base_seed: 20298755
proposed_root_games: 40
proposed_root_range: 20298755-20298794
reservation: not_reserved
implementation: reverted_after_full_pytest_failure
baseline_bundle: BENCH-fused-word-score-candidate.zip
baseline_bundle_sha256: 88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce
---

# Paired native pre-screen: defer max-score move materialization

## Question and hypothesis

Can `generate_plays_best` avoid constructing full `ScoredPlacement` values for every legal candidate by first calling `placement_score_total`, then materializing full move metadata only when the score exceeds the incumbent or ties its score? Max-score reply generation currently retains one move but calls `placement_scored_play` for every unique candidate, allocating main/cross words, strings, and copied placements for candidates it immediately discards. The deferred path should reduce candidate-side allocation and scoring work in the production reply path and may relieve the measured opening deadline bottleneck.

This is distinct from the failed compact-dedup, stack-score-spans, and score-origin experiments. It does not alter GADDAG traversal, score computation, search policy, or Python orchestration.

## Scope and invariants

- Only `mitsake/scrabble_native/src/movegen.rs` may differ as a native compile input.
- For every legal position, preserve exact best move identity, score, main word, cross-word order, row/column, direction, placements, and legal-play count.
- Preserve deduplication semantics and exact tie ordering via `beats_incumbent`.
- Score-only rejection must have identical legality and score semantics to full scoring. When a candidate can replace the incumbent, construct the full result and use the existing comparator for ties.
- No default, search-policy, time-cap, or Python changes.
- Baseline is frozen bundle `BENCH-fused-word-score-candidate.zip`, SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`. Candidate bundle must match its non-native members and ABI, with source-input delta limited to `movegen.rs`.

## Fixed gates

1. `cargo test` under `mitsake/scrabble_native`, release maturin build, and the full Mitsake pytest suite must pass before any seed reservation.
2. Run a 40-game paired isolated-bundle pre-screen on fresh block `20298715-20298754` with `benchmarks/paired_engine_benchmark.py`.
3. Keep only if legal-play throughput's paired geometric 95% CI lower bound is greater than 1.00, game-wall ratio's paired geometric 95% CI upper bound is less than 1.00, and `outcome_a` plus `spread_a` match on all 40 pairs. Missing or inconclusive evidence is FAIL / REVERT.
4. After the paired gate only, run the supplemental 40-game `benchmarks/benchmark.py` block `20298755-20298794`. It is descriptive and cannot override the paired decision.

The paired arm is a frozen-heuristic internal pre-screen, not Macondo and not a promotion result. Report score rate and spread with uncertainty; do not label them Win Rate vs. Macondo. No NASPA contact, NWL23 transfer, or champion/default change.

## Seed lifecycle

Both proposed blocks are currently **unreserved and uninvoked**. After the full correctness gate passes, reserve the exact paired and supplemental ranges in `docs/plan/benchmark-seeds.md`, advance TASK's next-unused seed pointer immediately to `20298795`, validate the lifecycle, and invoke only through the guarded harness. Never reuse either block after invocation.

## Outcome

**FAIL / REVERTED before benchmark.** Cursor changed only `mitsake/scrabble_native/src/movegen.rs`, using `placement_score_total` before materializing candidates that could replace the incumbent. Rust tests passed (**140 passed, 4 ignored**) when run with PyO3 pointed at the virtual environment and `PYTHONHOME` set to the actual Windows Store Python base prefix. Release maturin build passed. Full pytest produced **1,613 passed, 1 skipped, 1 failed** in 673.72s. The sole failure was the already-known Python opening-cap assertion: `depth2_trials_full=0`, 8 scheduled simulations, 9 reply generations, `reply_seconds=1.6647471`, `wall_seconds=1.8419493` against 1.2s. The same test failed on the committed baseline before this candidate (focused baseline run: 0 full trials, 9 replies, 1.3330432s reply, 1.4674813s wall), so this is not evidence of a measured candidate slowdown; the candidate simply failed the required full-suite gate. No benchmark ran, no performance/strength inference is available, and no seeds were reserved. Restored only `movegen.rs` and rebuilt the release extension from baseline. Proposed blocks `20298715-20298754` and `20298755-20298794` remain unreserved and unused.
