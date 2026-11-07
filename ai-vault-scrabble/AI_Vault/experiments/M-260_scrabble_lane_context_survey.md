# M-260 survey: reuse board-derived lane context in depth-2 move generation

## Finding

EX-244 exposed persistent-particle support failure and was closed without a strength conclusion. The next package changes to a bounded, information-free search optimization: reuse immutable board-derived move-generation context when the same root candidate board is searched repeatedly with different sampled racks. This is distinct from EX-232, which incrementally updated cross-mask values after simulated board mutations, and from EX-238, which parallelized independent rollouts.

## Source mechanism and transfer

Wolges documents Scrabble move generation as independent one-dimensional lanes, with each lane depending on its own board tiles and perpendicular cross sets. Its design notes that a seven-tile play changes only a subset of the board's lanes and that lane move data can be pregenerated and reused. See Andy Kurnia, [Wolges `details.txt`](https://github.com/andy-k/wolges/blob/main/details.txt), especially the “LANES” and “POSSIBLE FUTURE WORK” sections. Wolges identifies the project as MIT licensed in the same file. This experiment implements an independent, narrower transfer: precompute the anchor set and per-orientation/per-row anchor indexes for each post-root-move board, then reuse that context for repeated opponent reply generation across rollout trials. No Wolges code or data is copied.

## Why this is new here

The existing `generate_plays_best` recomputes `anchors(board)`, builds an anchor `HashSet`, and scans all 30 row/column lines to assemble each line's anchor indexes on every call. Depth-2 rollouts reuse the same post-root-move board across many sampled opponent racks, while `after_masks` are already precomputed once per root candidate. EX-232 only reduced cross-mask recomputation after board mutations; it did not cache the board-only anchor/line context used by repeated move generation.

## Preregistered package

One primary intervention: `search_depth2_movegen_context_cache=true`, enabling a per-root-candidate immutable move-generation context reused for the sampled opponent reply on that unchanged board. The context contains only deterministic board-derived anchors and lane index lists; rack counts, cross masks, trie, scoring, candidate ordering, sampled worlds, and all rollout values remain unchanged. Context construction and lookup are subject to the existing 6,000 ms decision deadline. The implementation remains opt-in.

Exploration court in both arms: Rust depth 2, 6,000 ms cap, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, legacy transitions, score/max-score reply, spread objective, threshold 6, and the score-sacrifice guard. The matched control disables only the context cache. This estimates the strength effect of improved throughput at a matched wall-time budget; it does not test the frozen EX-182 promotion court.

## Provenance

Mechanism reference: Wolges, Andy Kurnia, MIT licensed, [repository](https://github.com/andy-k/wolges) and [move-generation design notes](https://github.com/andy-k/wolges/blob/main/details.txt). We transfer the lane independence/reuse idea through an original Rust implementation, not source adaptation. No GPL code is used.
