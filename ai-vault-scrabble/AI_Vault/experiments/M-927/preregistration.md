# M-927 anchor membership development comparison

Register before candidate timing, 2026-12-03. Replace HashSet board-anchor membership with four u64 words, preserving anchor discovery, lane order, and legal move traversal. Scrabble anchor-based move generation remains unchanged. This is an engine efficiency component, not a new evaluation model.

Freeze baseline/candidate release binaries, full native source tree, Cargo inputs, Python bridge/rules/movegen sources, NWL23 and selected public fixtures before timing. Select first 16 distinct public predecision states with nonempty racks from sorted M-916 turn-log files/event order. Reused development states, never a fresh strength confirmation. M-925 outcomes remain closed.

Compare complete native_list_plays calls (including Python packing and result conversion), same host and NWL23, three paired blocks alternating baseline/candidate order. Each worker uses one frozen binary, loads lexicon outside timing, warms each fixture once then takes three complete calls per fixture. Require identical canonical move lists across every call/arm. Fail on any mismatch or worker failure. Record each elapsed call. Cap each worker at 120 seconds; capped results cannot pass.

Primary descriptive ratio: geometric mean across fixtures of median candidate time / median baseline time. Report 95% position-cluster bootstrap CI using 10,000 resamples, seed 927. Development gate: full parity, ratio <=0.95 and CI upper <1. No full-game or strength claim, no promotion from this cohort. Independent new position confirmation and preregistered game-level timing follow only if the gate passes. No lexicon assets or binaries are added to GitHub.
