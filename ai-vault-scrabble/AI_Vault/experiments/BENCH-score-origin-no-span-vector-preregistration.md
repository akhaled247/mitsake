---
title: Paired native pre-screen preregistration — omit unused score-span coordinates
audience: agent
agent_load: optional
date: 2026-12-06
candidate: score-origin-no-span-vector
proposed_paired_base_seed: 20298715
proposed_paired_games: 40
proposed_paired_range: 20298715-20298754
proposed_root_base_seed: 20298755
proposed_root_games: 40
proposed_root_range: 20298755-20298794
reservation: not_reserved
implementation: reverted_after_full_suite_failure
baseline_bundle: BENCH-fused-word-score-candidate.zip
---

# Paired native pre-screen: derive score origin without building a coordinate vector

**Status:** preregistered before source edit; implementation reverted after the full pytest gate failed. The proposed seed blocks were never reserved or invoked.

## Question and mechanism

Can `placement_scored_play` and the score-only `placement_score_total` stop allocating and filling `Vec<(usize, usize)>` for the main word span, since its only consumer is `span[0]` as the scored play's origin? The origin is already determined by `(fixed, start)` in `collect_scored_span` / `evaluate_placement`. Return that pair directly while keeping the face-byte vector needed for trie validation and leaving all cross-word vectors, order, scoring, legality, and tie behavior unchanged.

This targets the measured native `generate_plays_max_score` workload, which calls `placement_score_total` with the tracking flags off. The preceding fused-word-score paired pre-screen showed legal-play throughput is measurable and improved on the same native path. The proposed change removes one per-candidate allocation and coordinate-push loop without changing search policy or legal moves.

## Scope and invariants

- Only `mitsake/scrabble_native/src/score.rs` may differ as a native compile input.
- Do not replace heap `Vec` buffers with stack arrays; that is the distinct `stack-score-spans` hypothesis, which failed its throughput CI and must not be repeated.
- Preserve score totals, main/cross word legality, blank values, premium behavior, bingo bonus, cross-word order, placement order, and `ScoredPlacement.row/col` (the first coordinate in the main span).
- Preserve the API and all defaults. Do not change search, move generation, Python, or champion behavior.
- Baseline is the frozen fused-word-score candidate bundle, SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`; candidate bundle must match all non-native members and ABI and differ in exactly the declared native extension. Baseline identity versus the earlier four-game `20298311` arm remains unproven.

## Fixed gates

1. Full Rust `cargo test`, release maturin build, and full Mitsake pytest must pass before reserving seeds.
2. Fresh paired isolated-bundle run with 40 games on `20298715`–`20298754` using `benchmarks/paired_engine_benchmark.py`.
3. Keep only if legal-play throughput geometric 95% CI lower bound is **> 1.00**, game-wall geometric 95% CI upper bound is **< 1.00**, and `outcome_a` and `spread_a` are exactly equal on **40/40** pairs. Missing metrics or failed/inconclusive gates mean FAIL / REVERT.
4. After both blocks are reserved and lifecycle validation passes, run supplemental `benchmarks/benchmark.py` on `20298755`–`20298794`. It is descriptive only and cannot change the keep/revert result.

The paired baseline is an internal frozen-heuristic pre-screen, not Macondo. Do not call `score_rate` a Macondo win rate or make a promotion claim. No NWL23 transfer, NASPA contact, or champion/default change.

## Seed lifecycle

Proposed paired block: `20298715`–`20298754` (40 games). Proposed supplemental root block: `20298755`–`20298794` (40 games). Both are currently unreserved. After the full correctness gate passes, reserve both exact rows as `RESERVED_NOT_INVOKED`, update TASK's next-unused pointer to **20298795**, run lifecycle validation, then invoke. Never reuse these seeds after invocation.

## Outcome

**FAIL / REVERTED before benchmark.** Full Rust passed (**140 passed, 4 ignored**) and release maturin build passed. Full native-enabled pytest produced **1,612 passed, 1 skipped, 2 failed**. The route-schema failure (`test_ops_dashboard_state::test_parse_tasks_active_loop_phase`) was corrected by restoring the required three-part LOOP line, and that focused test passed. The remaining failure was `test_depth2_equity_gate::test_depth2_equity_gap_gate_skips_depth2_on_opening`: expected `baseline.last_stats.depth2_trials_full > 0`, observed zero full trials after eight scheduled simulations and nine opponent reply generations; the initial run recorded 1.337 seconds in reply generation and 1.477 seconds total against its 1.2-second cap. After restoring only `score.rs` and rebuilding the committed native baseline, the same test failed again with zero full trials, 1.928 seconds reply time, and 2.084 seconds total. Thus the suite blocker reproduces on baseline; it is not evidence about this allocation hypothesis. Do not weaken or skip the test. No bundle was created, neither proposed seed block was reserved, and no benchmark or metric was produced. The score-origin source change was restored to the committed baseline. Proposed blocks **20298715–20298754** and **20298755–20298794** remain unused.
