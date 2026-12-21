# M-990: in-memory word-map response-generation prototype

**Hypothesis.** A rack-subset word-map index can reduce repeated best-response move-generation time in Mitsake's depth-two simulations while preserving exact best-play results.

**Why this route.** The current gap audit reports that GADDAG/KWG move generation is present and prior local GADDAG/shadow variants are closed. M-951 production-like profiling nevertheless measured reply and own-response move generation at a median combined share above 95% of the sampled 12×8 decision wall; this makes a materially different indexed word-retrieval mechanism a reasonable prototype. Pinned Macondo v0.13.9 `movegen/wordmap_gen.go` uses a WMP to retrieve rack-subset anagrams for board anchors rather than recursively traversing the GADDAG. This route reimplements the idea independently; it copies no Macondo/MAGPIE code.

**Scope.** Add an opt-in, diagnostic-only in-memory word multiset index built from the already-loaded Trie and a best-play response path that queries it. Do not persist a lexicon-derived index, transfer NWL23 data, or change production/default routing. Read any existing local lexicon in place. Include blanks, cross masks, board playthroughs, open ends, ties, legal-play counts and scoring in the parity gate.

**Gates.** On small exhaustive fixtures, exact selected action, score, and legal-play count must match current `generate_plays_best`. On fresh local development/held-out response states, require at least 10% lower median response latency on both sets, no p90 latency regression on either, and report index build time and peak memory separately. If parity or the performance gate fails, remove only the M-990 prototype. A toy-fixture pass alone does not justify production integration. No match, official seed, champion/default change, or strength claim is authorized in M-990.

Sources: [Macondo v0.13.9 wordmap generator](https://github.com/domino14/macondo/blob/v0.13.9/movegen/wordmap_gen.go), [Macondo v0.13.9 move generator](https://github.com/domino14/macondo/blob/v0.13.9/movegen/movegen.go). Source commit recorded in the gap audit: `8a2a24b89445e52162b37ff850e2c1f944fca797`.
