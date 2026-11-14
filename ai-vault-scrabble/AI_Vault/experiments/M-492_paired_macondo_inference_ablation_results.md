# M492 collection failure ? paired block retired

M492 reserved 20 common seeds (20268273?20268292) for paired EX-182 games against Macondo v0.13.9 `SIMMING_BOT` and `SIMMING_INFER_BOT`, both with 3s contexts. The plain `SIMMING_BOT` arm stopped during seed 20268281? See exact trace: completed games and the partial game are enumerated in `M-492_partial_diagnostic.json`. The helper logged `context deadline exceeded`, then panicked in `ai/bot/elite.go:endGameBest` on an empty candidate list. The collector exited before completing the arm; the inference arm was not started.

Under the preregistered integrity rule, the entire paired seed block is retired. No paired statistic or strength interpretation is valid. This reveals a rare Macondo v0.13.9 endgame feasibility failure at a 3s context even though M490/M491 had no such crash. The failure is recorded as opponent/runtime feasibility evidence, not an algorithmic strength result.

The next step is a fresh five-seed paired feasibility screen at matched 10s contexts for both Macondo modes and Mitsake. It is intended only to establish whether a larger bounded context avoids this panic; it will not be treated as strength evidence.
