# M-384 — held-state nested search-cost diagnostic

## Question and hypothesis

M-383 validated three explicit nested timer boundaries. M-384 measures them on public positions that were not used in M-381 or M-382, to check whether the earlier full-decision cost pattern persists and to separate root-movegen cost from the remainder of the native search call.

**H1:** On identical held positions and identical 12-root sets, root movegen cost is allocator-independent within measurement noise; paired96 and paired144 costs differ mainly in native post-root work. The full-decision timer should enclose the native timer, and the registered residuals should remain nonnegative within 2 ms.

This is a timing mechanism diagnostic only. It has no move-quality, match, or strength endpoint. Do not inspect or report selected moves, move values, spreads, or game outcomes.

## Frozen position cohort and privacy

Use only `M-377_paired_sequential_observation_20266679.jsonl`, whose 40-game source cohort passed M-310 with 515/515 unseen-multiset checks and zero privacy violations. Do not use the M-377 candidate-return / holdout analysis artifact. Select deterministically from public search-seat turns by sorting `(seed, turn_index)`, requiring bag count 1–20 and a seven-tile acting rack, taking at most the earliest qualifying turn per seed, and stopping at 10 unique states. Reconstruct each `PublicView` from board, Mitsake's own recorded rack, public scores, bag count, and public unseen tile counts; verify unseen mass equals bag plus opponent rack size. Do not access the opponent rack, future draw order, selected action, candidate values, M-377 outcomes, or M-381/M-382 state sources. If fewer than 10 states satisfy the fixed filter, report the available count without widening eligibility.

These states are held for timing only. M-381/M-382 states and artifacts are excluded. No game seeds are reserved or consumed.

## Arms and execution

On every exact same state compare:

1. `uniform_fixed12`, 8 trials per root (96 requested evaluations).
2. `paired_sequential_halving`, 8 trials (96 requested evaluations).
3. `paired_sequential_halving`, 12 trials (144 requested evaluations).

Use Rust depth 2, NWL23, 6,000 ms internal cap, 12 candidates, `equity_score_union`, uniform unseen-rack model, max-score replies, spread objective, legacy transition/utility, and serial execution. Use the same deterministic agent seed for all arms within each state/repetition. Perform one excluded warm-up per arm on the first state. Measure three repetitions per state/arm; rotate arm order by `(state_index + repetition) mod 3`.

Before recording a row, require identical 12 root IDs across the arms and verify timer finiteness plus nested inequalities within 2 ms. Record only root IDs, the three new timer values, derived `native_post_root_ms` and `python_and_outer_ms`, requested/completed/fallback calls, and cap status. Do not persist chosen move or its value. If any arm caps, report it and exclude that state's affected incomplete-work comparison without retrying.

## Measures and interpretation

Primary descriptive timing contrasts are paired96/uniform96 and paired144/uniform96 ratios for root movegen, native post-root, native-call, and full-decision wall time. First take the median of the three repetitions within each state and arm; then report all state-level ratios, the across-state median, and percentile bootstrap 95% intervals from 10,000 state resamples using seed `3840001`. Report capped/incomplete cells separately. These are timing descriptions, not strength intervals or general compute guarantees.

The position-cost hypothesis is weakened if root-movegen costs differ materially by allocator on identical roots, if timer inequalities fail, or if the extra 48 calls do not increase native post-root duration on uncapped positions. Do not tune policy parameters from this cohort. Any subsequent playing-strength experiment needs a distinct preregistration and fresh allowed seeds.

## Execution integrity

Run M-310 provenance and state-accounting checks before timing. Freeze the M-377 source trace, M-310 audit, selector/diagnostic/analyzer scripts, M-383 source implementation, release extension, NWL23 lexicon, and this protocol before the first warm-up. Preserve all attempted rows and failures. No champion, default, EX-182, or promotion changes.
