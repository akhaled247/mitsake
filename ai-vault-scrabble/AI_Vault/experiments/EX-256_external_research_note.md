# EX-256 source research note: context deltas and Macondo WMP

**Reviewed:** 2026-11-23. **No code copied; no licensed lexicon or data used.**

## Selected mechanism: incremental movegen context

Mitsake `MovegenBoardContext::new` derives anchors from board occupancy, then scans all 30 row/column lanes to build sorted anchor indexes. An added tile can only affect its own square and its four orthogonal neighbors: anchors at those cells are the only memberships that may change. EX-256 implements this local update and verifies exact equivalence to full reconstruction. This is an internal representation optimization; its runtime assumption is that cloning the small anchor set/lane vectors and updating a bounded neighborhood costs less than rebuilding them. The test measures context construction only, so search-level benefit remains unverified.

## Divergent source candidate: Macondo/MAGPIE WMP

Pinned source inspected: [Macondo v0.13.9 `wordmap_gen.go`](https://github.com/domino14/macondo/blob/v0.13.9/movegen/wordmap_gen.go), [`movegen.go`](https://github.com/domino14/macondo/blob/v0.13.9/movegen/movegen.go), and its `wmp` package. WMP-aware generation records shadow anchors with playthrough blocks and tile counts, queries a word-map index for rack-subset anagrams by length, then places/scorers those words instead of always traversing the GADDAG at those anchors. WMP existence checks also tighten shadow bounds and best-leave bounds. It is enabled for classic Scrabble and disabled for WordSmog, whose anagram rules do not match the prebuilt classic lexicon. Macondo wires the WMP into each per-thread generator once.

**Assumptions and costs:** the WMP must be built for the exact lexicon/alphabet/board constraints; it adds a precomputed, lexicon-derived asset and memory footprint. It changes the move-generation route and therefore needs exhaustive legal-play/action/score/equity parity, including blanks, board playthroughs, exchanges and ties. Its source contains a `wordmap_gen` implementation derived from MAGPIE; Mitsake must not copy GPL code. Any derived NWL23 asset needs separately resolved rights, including transfer/runtime scope.

**Published project claim vs evidence:** the Macondo v0.13.0 release notes say the combined leave-map + row-cache change made simulations 1.27x faster. This is an upstream release-note claim about a combined change, not an isolated WMP result and not evidence of Mitsake strength. Macondo v0.13.9 includes WMP-aware move generation and dedicated equivalence/performance harnesses, but the cited claim cannot be assigned to WMP alone. Source commit for the locally pinned v0.13.9 module is `8a2a24b89445e52162b37ff850e2c1f944fca797`; project license notes record Macondo as GPL-3.0 and MAGPIE as GPL-3.0.

**Transfer decision:** WMP remains a higher-cost candidate for a future source-to-engine gap only if incremental-context integration fails or realistic profiling shows GADDAG traversal dominates. The smallest useful first step would be a tiny-lexicon WMP-vs-GADDAG exhaustive parity fixture, followed by a fresh realistic NWL23 simulation benchmark only after rights/host gates clear. A toy-only result cannot justify product integration.

## Primary sources

- Macondo v0.13.9 movegen WMP code: https://github.com/domino14/macondo/blob/v0.13.9/movegen/wordmap_gen.go
- Macondo v0.13.9 generator configuration: https://github.com/domino14/macondo/blob/v0.13.9/movegen/movegen.go
- Macondo v0.13.0 release note (combined 1.27x claim): https://github.com/domino14/macondo/releases/tag/v0.13.0
- Macondo pinned commit / license and provenance details: `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.
