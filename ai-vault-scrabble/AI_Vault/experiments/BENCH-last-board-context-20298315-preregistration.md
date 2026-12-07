# Paired native pre-screen: last-board max-score context

## Question and hypothesis

Does reusing one exact-board `MovegenBoardContext` in `generate_plays_max_score` improve repeated legal-play generation and reduce game wall time, while preserving every paired game result?

The candidate keeps one context per thread. Equal board bytes reuse anchors and lane indexes across rack queries; any changed board replaces the slot. Search policy and chosen-move semantics are intended to remain unchanged. This extends the existing context representation and reuse path (`MovegenBoardContext`, EX-251); it does not enable the opt-in multi-board cache or M-346 shadow bounds.

## Frozen arms

- Baseline ZIP: `BENCH-root-harness-20298311-engine-snapshot.zip`, SHA-256 `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc`.
- Candidate ZIP: `BENCH-last-board-context-candidate.zip`, SHA-256 `194d21f88f405dde2366c46423ff9d5b6029bb5780cbd871cc53b82519ed6433`.
- The bundles have identical 148 non-native members and one differing native extension (`scrabble_native/scrabble_native.cp313-win_amd64.pyd`). Native hashes: baseline `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3`; candidate `2f69c6f4c0f3275c72e3285d82c495414993c0ff3b177d06348f8f394fc3e255`.
- Baseline identity relative to the preliminary 4-game run is unproven. This is a frozen A/B control for this comparison only.

## Protocol

- Fresh block: base seed `20298315`, 40 paired games; alternating starter schedule; same seeds in both isolated arms.
- Local Windows host; CPython 3.13 amd64 native build; NWL23 local lexicon; WESPA double; Rust/native engine; frozen heuristic opponent; search 6 candidates x 4 trials, max-score reply evaluation, legacy rollout, depth 1.
- Run the paired harness. It alternates arm order for 20 paired movegen batches (3 warmups and 20 timed generations per arm per batch), then plays both 40-game arms serially. Record all output JSON, per-game results and wall times, paired confidence intervals, loaded module paths and native hashes.
- This is an internal heuristic pre-screen, not a Macondo comparison or promotion study. Per-game `wall_seconds` includes runner and heuristic overhead, so label it as a game-wall proxy.

## Preregistered outcomes and decision

Primary performance endpoint: geometric candidate/baseline legal-play generation rate ratio. Require its paired 95% CI lower bound to exceed 1.00.

Correctness/strength guardrail: all 40 paired `outcome_a` and `spread_a` values must be identical. Any difference fails the semantics-preserving hypothesis; the aggregate score-rate and spread deltas and their 95% CIs are still reported.

End-to-end efficiency guardrail: geometric candidate/baseline game-wall ratio. Require its paired 95% CI upper bound to be below 1.00 to support lower game wall time on this screen. If this is inconclusive or worse, do not claim reduced total thinking time.

Keep this change only if the full Mitsake test gate passes, every paired outcome and spread matches, the movegen-rate criterion passes, and the game-wall criterion passes. Otherwise revert only this cycle's `movegen.rs` change and record the exact failure or inconclusive result. No champion/default change follows from this screen.

## Source and implementation provenance

The cached data structure and output parity are in `mitsake/scrabble_native/src/movegen.rs`. EX-251 previously showed a local timing gain for the same context on a synthetic 12-word opening cohort, while leaving the cache opt-in; that result is narrow and is not evidence for this broader call path. See `EXPERIMENT_REGISTRY.md` entry EX-251 and `experiments/EX-251_movegen_context_cache_disposition.md`. The current experiment measures the default max-score path separately and does not reuse EX-251 observations or positions.

## Status / results

**FAIL / REVERTED.** Block `20298315–20298354` is **CONSUMED**. Do not reuse. Next unused official seed **20298355** (fresh preregistration required before any later `RESERVED_NOT_INVOKED`).

Paired harness exit 0; 40 heuristic games. Baseline and candidate outcomes/spreads identical **40/40** (both **22-0-18**; `score_rate` **0.55**, 95% CI **[0.394, 0.706]**; mean spread **+15.725**, 95% CI **[−17.805, +49.255]**). Movegen **209550.38 → 213492.03** legal plays/s; geometric ratio **1.02015**, 95% CI **[0.98867, 1.05262]** (inconclusive). Geometric game-wall ratio **1.00755**, 95% CI **[1.00091, 1.01424]** (regressed). Not Macondo; not promotion.

Keep criteria failed. Restored **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No champion/default change. No match currently running.

Summary: `experiments/BENCH-paired-prescreen-20298315.json`. Results: `experiments/BENCH-paired-prescreen-20298315_results.md`. Checkpoint: `session_checkpoints/2026-12-06-last-board-context-keep-fail-reverted.md`.

## Post-run provenance correction

Both bundles have identical 148 non-native members and differ only in native .pyd; both recorded the same pre-existing dirty search.rs hash 6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d; candidate engine porcelain additionally lists movegen.rs; but candidate inner MANIFEST.json is byte-identical to baseline and still names baseline native SHA 5a90e815..., with no compile-input hash for movegen.rs, so causal attribution to last-board-only is UNPROVEN. Keep FAIL / REVERTED and retain all metrics as descriptive for binary pair 5a90... vs 2f69.... No seed reuse.

