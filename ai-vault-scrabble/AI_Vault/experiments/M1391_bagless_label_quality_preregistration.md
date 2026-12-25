# M1391 preregistration — bagless exact-outcome label quality

## Question

How often does M1122's static/mixed continuation assign a different terminal W/D/L label than a completed bounded exact outcome proof from the first unfinished bag-empty state? Are differences concentrated in close-margin training rows? This is a label-quality screen, not a model or strength claim.

The motivation is specific: Macondo's first-party training log reports that greedy bagless self-play mislabels close games and that a quick 2-ply endgame search agreed with a full 4-ply solve 99.6% of the time. Mitsake has a bounded native W/D/L proof API, so test whether a small number of actual proof-backed corrections can justify a CPU value-head refit before attempting another large training run. [Del Solar, 2026-10-18](https://www.cesardelsolar.com/posts/2026-10-18-transformer-scrabble/).

## Frozen generation and proof protocol

Generate exactly 100 fresh self-play games using the unchanged M1122 local NWL23 generator policy: native equity top-2 greedy, top-4 stochastic, and top-8 stochastic, assigned by `(seed - start_seed) % 3`, with the same RNG transform and weights as `m1122_leaf_selfplay.py`. Use seed block **139100101–139100200**, not used as benchmark-match seeds. Do not inspect outcomes when selecting games; process every seed in order.

At the first state with an empty bag and `game.over == false`, record the state only in memory. Continue the original M1122 policy to terminal and retain its actual terminal outcome. If the combined racks contain at most 10 tiles, call `native_solve_endgame_outcome_bounded` once with root player equal to side to move, `max_rack_tiles=10`, and a 100 ms native budget. A result is a label only when `complete=true` and its category is non-null. Every timeout, over-cap state, or game with no unfinished bag-empty state remains unknown; never infer its category from fallback move or current spread.

For each proof-complete game, map the exact W/D/L category at the bag-empty root back to each same-game pre-root M1122 training row by actor seat. Compare with the original static-continuation label. Record game-level flips, prefix-row flips, and flips where the row's current absolute score margin is at most 20 points. The primary signal is the proportion of close-margin prefix labels that flip, with game-cluster bootstrap uncertainty; overall prefix flips are secondary. Group all rows by source game.

Independently recompute every static game's final scores from the recorded per-player move scores plus the terminal rack adjustment and require exact equality with `Game.scores` before using its original label. Do not serialize boards, racks, bags, move histories, solver fallback actions, or private tile assignments. Output aggregate counts, proof status/time/nodes, seed list, and source hashes only. This local self-play task uses no external match seeds.

## Decision rule

Require at least 50 eligible first bag-empty states and 20 completed exact proofs. Advance only to a separately registered, small matched value-head fit if at least 10% of close-margin prefix labels flip, the game-cluster 95% bootstrap interval lower bound is above 0, and exact proofs cover at least 20% of eligible states. Otherwise close; unresolved proofs remain unknown. This screen cannot change a default or establish playing strength.

## Evidence and resources

Persist one privacy-safe progress summary per game so interruption does not erase completed proof counts. Record host and native wall time separately, CPU time, proof nodes, and incomplete count. Freeze hashes of the generator, proof wrapper, native source/extension, local lexicon, this preregistration, and runner before starting any game. No seed reuse or post-result criterion changes.
