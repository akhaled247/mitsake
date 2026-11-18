# M613-to-M614 external move-ordering audit

**Retrieved:** 2026-11-14. **Purpose:** update the next experiment design before M614 preregistration.

## Primary sources and transfer

### Macondo endgame solver, v0.13.9

- Repository: https://github.com/domino14/macondo
- Exact module source downloaded for inspection: tag `v0.13.9`, commit `8a2a24b89445e52162b37ff850e2c1f944fca797`; Go module checksum `h1:zpTq7osjP3oau3C9Y4v3iP/oqaHpZHNqHBDpjJ/KCrU=`.
- License: GPL-3.0. No source, constants, or code were copied into Mitsake.
- Relevant source files: `endgame/negamax/solver.go` (`assignEstimates`, `assignEstimatesHeuristic`, `magpieOrdering` comments) and `endgame/negamax/heuristics.go` (stuck-rack fraction, conservation, build-chain estimates).
- Precise mechanisms: the older order prioritizes going-out moves; deeper nodes rank by score with a tile-count bias; it promotes a transposition-table hash move and handles repeated passes. The alternate MAGPIE-derived order uses score minus face value of tiles played, adjusts for stuck opponent tiles through a conservation term, and may reward a build-chain estimate. The module source says the alternate ordering is disabled by default because it used 20–25% more nodes on two wide positions and tied on the other named cases. That is an author-reported, narrow comparison, not an independent evaluation of Mitsake or of every component separately.
- Transfer: search ordering is measurable independently from minimax value. A cached principal action can be promoted before ordinary history order, provided it is validated against the complete legal set. The cached move is a search hint only; it cannot prune or change a score.
- Small experiment: extend only the bounded exact solver's transposition entries with the best legal action from each completed node, and test whether bringing that action forward on later visits reduces node count or increases exact completions under a fixed budget.
- Falsifiable prediction: on a fresh high-branching endgame cohort, TT-action-first search will complete more exact roots or expand materially more nodes at equal time than the current history-order solver. It should do so only when a legal cached action is actually promoted; zero promotions falsifies the proposed mechanism's relevance on this cohort.

### Quackle's documented static move estimate

- Documentation: https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html (retrieved 2026-11-14; page gives authors but no release/version identifier).
- Mechanism: score plus estimated leave value ranks moves and forms a limited candidate list for simulation. This is a midgame candidate-generation stage, not evidence that score-plus-leave is a good full-width exact-endgame alpha-beta order.
- Transfer: use it only as a possible cheap ordering comparator; do not conflate its empirical purpose with exact endgame search.
- Quackle code/license was not downloaded or copied.

### Macondo author's implementation notes

- https://domino14.github.io/macondo/howitworks.html (retrieved 2026-11-14; author-maintained description, page has no version pin).
- The note describes endgame alpha-beta with response moves sorted by score, plus transposition tables and aspiration windows. This is implementation documentation, not a controlled comparison.

## Design consequence

Retain Search structure and endgame solving as the M614 primary family selected by the post-M613 three-family slate. Replace the weakly specified “cheap tactical ordering” direction with a single, testable TT-action-ordering mechanism. The new exact-action cache path is materially distinct from merely sorting all moves by static score/leave and targets an evidence-supported gap: M613 exposed ordering-sensitive node growth, while current bounded-search entries store only value and bound. M614 must use fresh positions, preserve all legal actions, and compare exact root values whenever completed. No production integration follows from a mechanism-only result.
