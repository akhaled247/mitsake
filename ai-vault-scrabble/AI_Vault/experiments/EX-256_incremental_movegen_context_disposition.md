# EX-256 disposition: incremental child movegen context

**Tier-2 mechanism pass.** The source freeze hashes matched before execution. The focused Rust suite passed 3 tests with no failures (one existing incremental cross-mask test also matched the filter); one timing test was ignored in this debug run. The bounded release timing test then passed all three occupancy fixtures.

## Results

- Exact anchor-set and all 30 lane-index vectors matched full reconstruction across opening, midgame, and crowded fixtures plus 64 deterministic connected placements (67 transitions total).
- Best-play output from the incremental context matched the independently rebuilt context on the frozen miniature lexicon fixture.
- Across 10,000 operations per arm and fixture repetition, median incremental/full context-construction ratios were 0.1074 opening, 0.1196 midgame, and 0.1183 crowded. Their geometric mean was 0.1150, an 8.70x context-construction speedup; the registered <=0.85 gate passed.
- The timing batch took 1.75 seconds after release compilation. Pre-existing unused-mut/dead-code warnings appeared; none concern this method.

## Interpretation and limits

This validates the local delta mechanism and shows a large isolated reduction in constructing `MovegenBoardContext`. The transition fixtures use occupancy-only synthetic boards, and the move-output fixture uses a tiny in-test trie. The method is not yet wired into search, so this does not demonstrate end-to-end decision speed, more completed search work, competitive strength, or production safety. It does not clear host or NWL23 rights gates. No seeds, external word data, defaults, or champion state changed.

Preserve the result as a promising runtime steppingstone. Before search integration, preregister a separate opt-in integration test that exercises the actual parent-placement-child path, compares exact legal moves and fallback/deadline behavior, and measures complete synthetic decisions rather than context construction alone. Any later realistic timing or strength panel still needs applicable host/rights clearance, fresh preregistration, and the established promotion court.


External mechanism audit and source references are archived in EX-256_external_research_note.md. The WMP path is retained as a distinct, higher-cost alternative; its upstream 1.27x note covers a combined change and is not treated as a WMP-only or Mitsake result.
