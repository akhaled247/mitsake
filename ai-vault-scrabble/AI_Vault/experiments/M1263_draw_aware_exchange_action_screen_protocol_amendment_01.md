# M1263 protocol amendment 01: pre-result type error and fresh seeds

The first M1263 invocation stopped on its first context before emitting any value result. `leave_value` received `Tile` objects instead of tile-token strings while constructing the simulated post-exchange rack. The runner and stderr log preserve this failure. The original choice/reference seed block is retired because the first context's choice-world randomness had already been consumed.

The runner now converts kept and replacement tiles to the same string-token form used by the existing leave evaluator. The frozen 59-context cohort, action-value equation, choice/reference world counts, replicate counts, bootstrap, and advancement criterion remain unchanged. The rerun uses fresh seeds: choice `126304021`, reference `126304121`, bootstrap `126304221`.

No aggregate or decision was inspected from the failed attempt. There is no criterion change.
