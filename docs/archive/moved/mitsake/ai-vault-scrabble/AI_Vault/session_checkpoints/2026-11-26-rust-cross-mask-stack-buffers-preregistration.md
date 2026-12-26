# Local preregistration: stack-backed cross-word runs (2026-11-26)

## Change under evaluation
Replace per-square temporary `Vec<u8>` allocations in `board::cross_mask_at` with fixed `[u8; BOARD_SIZE]` stack buffers. Keep traversal order, blank-to-letter interpretation, reversal of the before-run, and trie query unchanged. Each run is bounded by the 15-cell board dimension.

## Correctness gate
Run the asset-free native incremental cross-mask tests, including the 40-placement occupancy sequence and two-ply fixed-world parity test. The paired decision profiler must also pass identical selected-action and completed-work checks. Any failure rejects the implementation; no tuning on the 45-state cohort.

## Frozen performance workload
Use the existing 45 public M794 predecision positions only. The profile reads public board, scores, bag count, player, and rack sizes, then generates inventory-valid synthetic racks. Compare full mask rebuild against incremental mask updates on the same current binary: Rust seed 0, `equity_score_union`, 12 candidates, 8 trials, depth 2, score inner evaluation, nine paired repetitions, 60,000ms cap, diagnostic stage timing. Alternate arms by the profile's fixed order rule.

## Measurements
Primary diagnostic: per-decision median `diagnostic_cross_mask_ms` in the rebuild arm, compared descriptively with the existing pre-change nine-repetition artifact `2026-11-26-rust-incremental-cross-masks-all45-9rep.json`. Also report paired total trajectory wall, treatment/control ratio, position wins, and work parity. Because the pre-change build was collected earlier, cross-build timing is descriptive; do not treat it as a fresh randomized causal estimate. Keep the change only if correctness passes and the diagnostic stage is not slower; no default/champion or strength claim.

## Boundaries
Configured local NWL23 KLV2 read in place only under existing authorization. No cloud transfer, M821 outcomes, source-game seeds, match outcomes, or new seed reservation.

## Artifact
`2026-11-26-rust-cross-mask-stack-buffers-all45-9rep.json`
