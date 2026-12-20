# M1214 M742 information-set reply-cache profile

**Class: seedless algorithm-performance diagnostic. No strategic-value or strength claim.** M742's sampled-history sequence-form solver passed synthetic correctness but its first Scrabble feasibility attempt timed out before identifying the bottleneck. M1214 tests one materially scoped optimization: memoize legal opponent replies by the full public information state (board fingerprint, actor rack including blank identity, and lexicon identity), so hidden worlds with the same observable state do not repeat move generation.

## Frozen fixture and comparison

Use a new deterministic local `Game.new` source seed **12140001**, apply exactly ten legal max-score plays with the existing `tie_key` tie-break, and require a nonterminal root with at least two legal plays. The exact source seed was checked for prior repository use and was absent. Persist only public digest and aggregate counts; do not persist source racks, bag order, move sequence, scores, hidden-world assignments, terminal payoffs, strategies, or regrets.

On this one public fixture, compare the existing uncached M742 tree builder with a profiling-only memoized `generate_plays` wrapper. Use three paired repetitions in order baseline/cached, cached/baseline, baseline/cached; rebuild the hidden-world copies inside every repetition and clear the memo table between repetitions. Measure tree construction, sequence-form compilation, and two exact primal/dual LP solves separately. Compare compiled payoff matrices, realization constraints, information-set/action support, and solved value exactly/tolerantly (`<=1e-8` duality gap). Report move-generation calls, cache hits, per-pair wall times, and hashes. Total runner wall cap is 120 seconds; persist stage progress without private or payoff data and do not retry this fixture if incomplete.

The cache earns a performance keep only if semantic parity passes, it has at least one hit, and median paired tree-build wall time improves by at least 10%. Otherwise do not integrate it or expand the M742 competitive route. The measured question is adapter feasibility only; this cannot promote a champion or justify a Macondo strength panel.

No official/match seeds, games, external opponents, or M1099 outcomes are used. This is a new local development fixture, distinct from M742 seed 7420001 and all registered match blocks.
