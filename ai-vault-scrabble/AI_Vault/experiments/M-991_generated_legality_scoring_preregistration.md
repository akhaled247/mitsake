# M-991: reuse move-generator legality proofs during scoring

**Status:** prospective diagnostic registered 2026-12-12 before implementation and timing.

## Hypothesis

Mitsake's GADDAG/trie traversal establishes that each generated main word is in the loaded lexicon, and its exact per-square cross masks establish legality of each newly formed perpendicular word. The current best-play record path then calls `placement_scored_play`, which walks the main word and cross words through the Trie again while also collecting score and word metadata. A diagnostic best-play path that trusts those two already-established legality facts, while retaining the same placement and scoring calculations, will preserve the selected play, score, placements, and legal-play count while lowering response-generation latency.

The optimization is limited to the best-play terminal-record path. Existing public/default APIs continue validating words. The diagnostic entry point requires cross masks produced by `pack_cross_masks` for the same board and lexicon; it must not be called with arbitrary or stale masks.

## Basis and scope

This is a distinct internal movegen/scoring optimization, not a retry of M-990's word-map retrieval, M-989 rack sampling, the closed sparse-cross-mask edge iteration, or closed shadow-bound routes. The mechanism follows from the existing local traversal and mask contracts in `scrabble_native/src/movegen.rs` and `board.rs`; no external code is copied. No production/default routing, champion change, external match, official seed, or strength claim.

## Frozen comparison and gates

- Control: existing release `best_play` with full `placement_scored_play` Trie validation.
- Treatment: opt-in diagnostic best-play call using exact `pack_cross_masks` output and skipping only redundant main/cross Trie membership checks during terminal scoring.
- Cohorts: 8 fresh development and 8 fresh held-out public states from separate local deterministic GreedyAgent games. No M-990 profile states/seeds.
- Seven alternating AB/BA calls per state after one warmup; report per-state median latency, cohort median latency ratio, p90, index/build overhead (none expected), and action/count parity.
- Correctness gate: exact selected move tuple and legal-play count on every measured state, plus focused Rust tests for openings, hooks, play-throughs, blanks, crossing plays, and malformed cross-mask behavior through the ordinary validated API.
- Keep diagnostic only for further consideration if treatment/control median latency is <=0.90 in both cohorts, no cohort p90 regression, and every parity check passes. Otherwise remove only M-991 code and record the failed hypothesis and exact result.

All timing is local best-play response latency, not game-total thinking time. A pass would justify a later production-integration review only; it cannot support a strength claim or change defaults.
