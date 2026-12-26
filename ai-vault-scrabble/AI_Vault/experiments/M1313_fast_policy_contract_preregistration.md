# M1313 fast self-play / production static-rank contract check

**Status:** outcome-free development diagnostic; no match-seed reservation or strength claim. **Date:** 2026-12-22.

## Question

Does the `native_topk_static_equity` entry point used by fast self-play produce a mathematically valid top-six static-equity list and the same candidate order/support as production `native_rank_search_candidates(..., candidate_pool="equity")` on the same public states? Determine whether any differences come only from equal-value tie ordering, or from unequal utility, support, or comparator behavior.

## Frozen inputs and cases

Use eight fresh roots from distinct deterministic SearchAgent-vs-Greedy games, seeds `13113001-13113008`, admitting the first player-zero play state per game with bag count 20-45 and at least ten board tiles. On each actual board, also evaluate a synthetic seven-tile rack containing duplicate letters and a blank. Confirm the configured NWL23 KLV2 is loaded and record its path/hash and the compiled extension hash.

For every case, compare both native APIs at K=6. Independently rank the complete native legal-play list by `(production equity, score, tie_key)` and require exact parity from the production API. Require every fast API value to equal the declared static equity and its returned values to be nonincreasing. Classify fast-vs-production sequence differences as equal-value tie order, tied top-six boundary support, or non-tie mismatch. Retain no hidden opponent rack or game outcome.

## Decision rule

If complete-list production parity, static-value parity, and fast monotonicity all pass, and differences are confined to equal-equity ties, document the API-specific ordering and make no arbitrary source change. Any unequal-value inversion, loaded-KLV value mismatch, or production comparator mismatch is an actionable contract defect; reproduce it with a focused test before correction. This diagnostic does not claim that either self-play policy improves competitive strength. If an actual-state top action difference is found, estimate its downstream materiality separately with prospectively fixed legal continuations before changing the training policy.
