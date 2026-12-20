# M1215 M742 exact public-state reply-cache implementation check

**Class: seedless correctness/performance feasibility diagnostic. No strategic or strength inference.** M1214's uncached tree build exceeded its 120-second cap on fixture seed 12140001 before a paired cache run. M1215 tests a direct exact optimization on a new fixture: memoize top legal replies by the complete inputs to move generation (board fingerprint, sorted physical rack tokens with blanks represented as blanks, and stable lexicon cache token). This merges repeated move generation for hidden-world copies that expose the same opponent information state.

## New fixture and fixed checks

Use development seed **12150001**, checked absent from prior repository use, apply exactly ten max-score legal plays with the current `tie_key` tie-break, then build the existing M742 three-world/two-root/two-reply tree using the cache. Do not reuse M1214 seed 12140001. Persist only public fixture digest and aggregate counts; never persist source racks, hidden-world assignments, ordered bag, move sequence, terminal payoffs, policies, or regrets.

Require the fixture to be nonterminal with at least two legal roots. For the three-world/two-root adapter, the exact cache should produce four distinct `(board, rack, lexicon)` keys and two repeated keys (worlds 0/1 share the same opponent rack for each root). Require six requested reply supports total, four underlying legal move-generation calls, and two cache hits. Require all reply supports legal, the compiled matrix and realization constraints finite, a sequence-form primal/dual gap at most `1e-8`, and successful completion within a 120-second parent cap. The unit check separately verifies same-key reuse and changed-rack invalidation on a small lexicon.

This is one candidate-only feasibility check after M1214's baseline timeout; it does not estimate a wall-time ratio or claim a measured speedup. Failure stops the M742 implementation path pending a materially different algorithm. No match/official seeds, games, external opponents, outcomes, or defaults are touched.
