# M668 Stage 2 preregistration: full exact-solver key comparison

**Date:** 2026-11-16, after the corrected Stage 1 key benchmark and before adding the comparison seam or timing solver outputs.  
**Primary family:** Runtime, correctness, and measurement infrastructure (same registered M668 mechanism).  
**Status:** authorized by the M668 Stage 1 gate; test-only integration comparison, production key remains unchanged.

## Hypothesis

The exact `[u8;27]` rack/bag count key that was 2.0841x faster in the preregistered key-only benchmark will also reduce full alpha-beta endgame solve time on identical bag-empty 8-tile synthetic positions, without changing exact score or chosen root action.

## Treatment and baseline

- **Baseline:** current `state_key` plus the production `alphabeta` / `solve_exact` search.
- **Treatment:** identical search, legal action generation, move ordering, bounds, and root logic, with only the state-key provider changed to the fixed count-array prototype.
- Compare both in one release Rust test process through a generic test seam. The existing production `solve_exact` call remains bound to `state_key`; no runtime flag or public behavior changes.
- Use 16 deterministic bag-empty snapshots from the existing native endgame fixture, with four tiles per rack (eight total). The frozen builder varies rack multiset/order, blanks, scores, player-to-move, and board within the fixture while retaining finite exact-search completion. No Macondo data, labels, external seeds, or user positions are used.

## Correctness and timing protocol

For every state, compare exact score, pass/play status, and canonical root placement identity. Compare expanded-node counts too; with the same search and equivalent key identity they should match exactly. Before timing, require the compact and baseline transposition maps to preserve all 16 fixed-state identities and a separate one-tile bag mutation.

Warm both key paths with five solves per state. Then run five paired solver repetitions per state, alternating order by repetition. The primary is the median of 80 paired per-position ratios `baseline_wall_ns / compact_wall_ns`. Record nodes and wall time per state, total panel time, and max slowdown. Use release Rust tests and monotonic `Instant` timing. Hard cap: 600 seconds.

**Pass gates:** (1) all exact action/value/node parity checks pass; (2) median paired solve-time ratio is at least **1.10**; (3) no state has a median compact-key slowdown greater than 20%; and (4) total timed work completes within 600 seconds. A failure stops before any broader integration or competitive panel.

The comparison seam and fixtures are frozen before execution. If any fixture fails to complete within the cap, preserve partial timing only as feasibility evidence; do not substitute fixtures or drop the state. No threshold, input, search ordering, or solver setting may change after observing timing.

## Interpretation

A pass demonstrates a full-solver runtime mechanism on this synthetic fixture set only. It does not demonstrate that threshold-8 endgames become practical on reachable games, improve strategy, or beat Macondo. A later fixed-position study on frozen reachable roots and a separate equal-compute strength study would still be required before production adoption. M665/M666 artifacts remain closed and are not inputs.
