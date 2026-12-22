# M1326 — shared super-rack max-score preflight

## Question

Do independently sampled depth-one opponent racks on fresh post-root boards form a small enough coordinatewise super-rack, with enough reused legal work, to justify an opt-in score-only shared traversal against Mitsake's existing optimized batched per-rack maximum-score path?

## Frozen method

- Collect the first eligible player-0 state in each fresh native max-score self-play game, seeds `13260001–13260016`: bag count 20–45 and at least 10 placed board tiles. Choose its native max-score play and inspect the resulting post-root board.
- From that state’s public unseen multiset, draw eight independent opponent racks of the known rack size with deterministic world seed namespace `M13260210`. Group consecutive racks into four pairs per root. Do not use the actual hidden rack or future bag.
- For each pair compute its coordinatewise natural/blank super-rack, tile count, and overlap. Evaluate both racks with `native_max_play_score_batch`. Generate the shared superset with `native_list_plays` on the super-rack and time the existing M679 shared-super-rack likelihood traversal as an upper-cost proxy for a score-only reducer. Alternate the order of three paired timed repetitions. Check shared legal counts against the optimized independent batch counts.
- Persist only aggregate counts/timings and hashes. No board, rack, move, word, score list, leave, or hidden-world content is serialized.

## Advance gate

All shared/independent legal counts must match, every pair must fit the existing 15-tile path bound, median shared-superset expansion (`superset moves / total independent legal moves in its pair`) must be ≤2.0, and its 90th percentile ≤4.0. The shared likelihood upper-cost proxy must have median time ratio ≤1.5 and 90th percentile ≤3.0 versus `native_max_play_score_batch`. A failed gate closes this score-only adaptation without source changes or threshold revision. A pass authorizes implementing an opt-in score-only reducer and testing exact per-rack maximum scores before any strength or integrated-clock claim.

## Limits and provenance

This is a compute feasibility screen, not a rollout-strength test. M679 already proved exact shared legal identities/counts and probabilities on its fixtures and measured low-bag likelihood speed; M1326 tests transfer to ordinary independent rack pairs and optimized max-score batches. The shared likelihood's extra equity work makes it an upper-cost proxy, not the candidate implementation itself. The underlying shared GADDAG idea follows Gordon's Scrabble move-generation work; no third-party engine source is copied.

- [M679 disposition and runtime evidence](M-679_disposition.md)
- [Gordon, “A Faster Scrabble Move Generation Algorithm”](https://doi.org/10.1002/spe.4380240205)
