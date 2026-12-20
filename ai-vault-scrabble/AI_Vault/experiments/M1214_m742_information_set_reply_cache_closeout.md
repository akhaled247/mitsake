# M1214 M742 information-set reply-cache profile closeout

**Verdict: INCOMPLETE / PARENT WALL CAP. No performance or strategic inference.** The new local fixture built successfully from development seed 12140001 in 4.269 s and contained 39 board tiles, bag count 47, and 457 legal root plays. The first uncached sampled-tree build did not finish before the registered 120 s parent cap. The parent killed the worker. No arm pair, compiled payoff matrix, LP value, cached run, or hidden-world result was produced.

The durable progress log contains only `fixture_build_started` and `fixture_ready`, confirming that the stall is in the uncached tree-building stage. This does not identify which individual reply move-generation call dominates, but it establishes that this path is infeasible at the current cap on this new root. Seed 12140001 is retired for this profile and must not be replayed. No M742 source/default changed, no match seed was used, and no strength claim follows.

Artifacts: preregistration, progress JSONL, and runner `mitsake/scripts/m1214_m742_information_set_reply_cache_profile.py`. The nonexistent results file is intentional: the registered arm comparison did not complete.
