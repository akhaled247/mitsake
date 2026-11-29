# EX-256 preregistration: incremental child move-generation contexts

**Primary family:** Runtime / representation. **Tier:** asset-free correctness and feasibility; no NWL23, game data, official seeds, Macondo calls, or strength claim. **Status:** preregistered before implementation.

## Divergent candidates considered

1. **Incremental board-context update (selected):** derive anchor membership and sorted per-lane anchor indexes from a parent `MovegenBoardContext` after a placement. This targets work repeated for distinct child boards in depth-2 search. Cost is low and the board-only invariant can be checked against full reconstruction.
2. **MAGPIE/Macondo WMP subrack anagram generation:** index words by tile multiset and enumerate words fitting shadow anchors. Macondo v0.13.9 exposes this in `movegen/wordmap_gen.go`; its direct search potential is higher but implementation is substantial and lexicon-dependent. A toy-only pass cannot establish useful NWL23 speed, so defer until rights and host gates allow realistic evaluation.
3. **Adaptive root-support selection:** bias compute toward a wider move set. EX-283–286 already tested uniform widening and paired halving; those variants failed agreement/work gates. No unchanged repeat is justified.

## Hypothesis and mechanism

For a child board formed by adding a legal move's placements, anchors can change only at the newly occupied cells and their orthogonal neighbors. Starting with the parent anchor set, recompute membership only for those affected cells. Update the corresponding row/column lane indexes by ordered insertion/removal. This should produce a context identical to `MovegenBoardContext::new(child)` with less work than rescanning all 225 cells and all 30 lanes.

**Prediction:** exact anchor/lane parity for every tested transition and at least a 15% reduction in geometric median context-construction time across the frozen opening, midgame, and crowded-board fixtures. This is a search-throughput feasibility result only; it does not establish faster decisions or stronger play.

## Baseline and treatment

- Baseline: current `MovegenBoardContext::new(child)` full reconstruction.
- Treatment: derive child context from an existing parent context and the placements; the production cache/defaults remain unchanged.
- Inputs: fixed deterministic synthetic board/placement fixtures at three occupancy regimes, with edge, center, touching, crossing, and multi-tile placements. No word list or lexicon asset is used because anchor geometry depends only on occupancy.

## Verification and budget

1. Compare exact `anchor_set` and every lane index against full reconstruction on all fixtures and on deterministic generated placement transitions.
2. Compare cached and uncached max-score legal-move results where a miniature in-test lexicon is sufficient; no external word data.
3. Run one release-mode timing batch with paired order reversal, at least 10,000 operations per fixture and three repetitions; total wall cap 60 seconds. Record build mode, per-fixture ratios, and raw timings.
4. Stop on any invariant or move-output mismatch. Do not tune fixtures or thresholds after timing observations.

**Primary metric:** geometric mean incremental/full context-construction wall-time ratio. **Falsifiers:** any parity mismatch, delta update slower on the geometric mean, or the preregistered >=15% reduction gate fails. A pass only authorizes broader, fresh runtime evaluation after project host/rights gates clear; it does not authorize integration or a default change.

## Source and provenance

Mitsake baseline: `mitsake/scrabble_native/src/movegen.rs`, `MovegenBoardContext::new`, and `board.rs::anchors`. The related Macondo/MAGPIE WMP mechanism was reviewed as an alternative, not copied. No external code or licensed data enter this experiment.

## Amendment 01 - metric wording clarification (before source freeze or execution)

The hypothesis section used “geometric median” while the primary-metric section specified the geometric mean of per-fixture ratios. The registered primary metric controls: take the median of the three paired timing ratios within each fixture, then the geometric mean across the three fixture medians. The >=15% prediction gate, fixtures, code, budget, and falsifiers are unchanged. No code, test, or timing batch had run when this clarification was recorded.
