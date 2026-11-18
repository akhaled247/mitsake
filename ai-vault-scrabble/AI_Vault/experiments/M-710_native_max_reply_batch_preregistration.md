# M710 preregistration: exact native max-reply batching

**Date:** 2026-11-17. **Primary family:** Runtime, correctness, and measurement infrastructure. **Family-streak effect:** none (infrastructure-only; no playing policy is tested). **Purpose:** determine whether the existing native max-score batch API can exactly replace full legal-reply-list materialization in one-reply search.

## Evidence and hypothesis

M709's one-reply ranker needed only the maximum legal opponent reply score for each candidate root action and hidden rack. Its implementation called `native_list_plays`, materialized every reply, then took `max(score)`. This contributed to a 100,000 expansion cap miss on one heldout root. The repository also exposes `native_max_play_score_batch`, which returns exact max score and legal-play count for a rack batch on one board.

Hypothesis: on fresh legal boards and common rack-support sets, `native_max_play_score_batch` exactly matches independent full-list maxima/counts and reduces paired wall time by at least 20% on the median state, while being no more than 10% slower at the 90th percentile.

This experiment tests an existing native primitive and its suitability for M709's workload. It makes no playing-strength claim and does not re-evaluate M709 states.

## Fresh fixtures and comparison

Use deterministic local self-play source seeds **7100201-7100220**, one reachable public board per complete game after the first 12 plies. For each state, create 16 physically supported seven-tile racks from the public unseen pool with a fixed per-seed sampler. Store board, lexicon identity, and proposed rack tokens only; no hidden rack or bag order. Retire the entire frame after collection.

For every board/rack row, the reference is `native_list_plays(board, rack, lexicon)` followed by direct maximum score and legal-move count. The treatment is one call to `native_max_play_score_batch(board, racks, lexicon)`. This preserves complete legal support and uses no approximation. Check score, count, empty-move behavior, blanks, duplicates, and rack order. Repeat each arm five times after one unscored warmup, paired by state and randomized arm order. Record Python/native/lexicon hashes, per-state timings, and paired ratios.

## Gates and falsification

Tier1 correctness is a hard gate: exact max score and count equality for every rack, with no missing/illegal moves in dedicated fixtures. Tier2 passes only if parity remains exact on all 20 fresh boards, median paired batch/reference latency ratio is <=0.80, at least 15/20 state medians favor the batch call, and the 90th-percentile paired ratio is <1.10. A speed gate failure rejects the expected performance benefit but does not invalidate the existing API.

If Tier1 fails, do not consume Tier2 seeds. If Tier2 fails, preserve the result and do not tune on these states. No M709 board or root is reused. M709's three completed heldout values remain sealed from tuning; the timed-out heldout root and unattempted fifth root remain unopened.

## Implementation and promotion limits

The M710 treatment is opt-in instrumentation only. Do not change `analyze_public_view_one_reply`, production defaults, champion, or EX-182 until this fresh test is frozen and complete. A passing runtime result only licenses a new M711 preregistration using the optimized primitive on a fresh root cohort; it does not license replaying M709 roots. Next fresh Macondo seed remains 20296618.

No third-party code is imported or copied. The mechanism is an existing repository native API; the result will be reported as an exact parity/latency measurement.
