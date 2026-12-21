# M1091 integrity stop

Seed 20301802 is `INVOKED_RETIRED`; do not resume its seat swap or reuse it.

The first seat game completed in 23 plies. The Windows runner captured its WSL child return code separately as 0. Its full per-decision actor-only JSONL trace was durable. The first replay audit rejected it because the auditor compared serialized board rows (strings) with reconstructed row arrays. After normalizing the public view representation, the same trace replayed all 23 actions legally and verified board, actor, score and bag continuity. The game used 3,076 ms Mitsake and 5,693 ms Quackle cumulative decision wall, below 60 seconds each; one turn exceeded 2.1 seconds, so no hard turn cap is claimed.

The preregistered runner stopped before seat 1 because its frozen audit implementation returned failure. Do not resume the block after changing the frozen runner. No paired inference or strength claim. The source fix and new preflight/audit must be frozen before using a fresh seed.

Artifacts: `M1091_quackle_replay_clock_feasibility_preregistration.md`, `M1091_seedless_preflight.json`, `M1091_game0.process.json`, `M1091_game0.trace.jsonl`, raw stdout/stderr, and `M1091_summary.json`.
