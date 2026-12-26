# M1370 preregistration — low-cap SIMMING clock feasibility

**Scope: development-only mechanism screen.** No official match seeds, outcome labels, game-strength comparisons, or M1368 trajectory positions are used.

Run pinned Macondo v1.0.8 `SIMMING_BOT` policy on fresh local self-play with one worker and `SimStopCap=10` rollouts, `SimPlayCap=10000`, endgame and pre-endgame enabled. Use a direct SIU host stop with a 1,900ms search limit and 50ms stop grace (2,050ms maximum wall), local NWL23, English distribution, and fresh development seed 13690003. Record at most 40 plies, stopping at natural game end or the first timeout/error. Each accepted move must parse and apply legally. Record per-turn wall only; do not calculate final scores or W/D/L.

Pass only if there are no search, parsing, or play errors; every observed turn is legal and <=2,050ms; and either 40 plies complete or the game ends naturally. Passing supports a fresh prospective comparison against this 10-rollout budgeted Macondo configuration only. It does not clear the standard SIMMING rung and cannot change champion defaults.

Evidence: `M1370_simming_clock_probe.json`, source freeze, and closeout.
