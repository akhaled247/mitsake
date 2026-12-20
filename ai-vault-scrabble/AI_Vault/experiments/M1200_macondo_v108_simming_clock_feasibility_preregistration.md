# M1200 Macondo v1.0.8 SIMMING clock feasibility

**Scope: one-game seedless protocol and timing feasibility only.** M1199 stopped before game start because the v1.0.8 autoplay schema rejects `simThreads`. M1200 preserves the registered game but uses only the supported configuration: one game thread, `SIMMING_BOT`, `minSimPlies=2`; v1.0.8 reserves the player-config `sim_threads` field, so no per-bot simulation-thread override is claimed.

Build Macondo source tag v1.0.8 (`47c8c952c477f90d117659651773e526d16bb69e`) with only instrumentation in `automatic.GameRunner.PlayBestTurn` that logs player index, turn index, and elapsed wall around the existing `BestPlay` call. No search, bot, game, or timeout logic changes. Record source diff and binary hash. Use official v1.0.8 local NWL23 data and the M1194 persistent loopback worker.

Run exactly one unpaired NWL23 game at development seed `118500612`, one Macondo game thread: SIMMING p1 (`minSimPlies=2`), Mitsake CUSTOM_BOT p2 (six equity roots, four depth-one trials). Trace every worker action and every Macondo `BestPlay` duration. Stop at the first nonzero exit or worker error; no retry. Do not inspect winner, score, spread, or game outcome. This is not an official benchmark seed.

Feasibility pass requires exit zero, a completed game, equal counts of worker actions and Macondo custom turns, all custom requests assigned to p2, zero bridge errors, a timing record for every completed decision, finite nonnegative durations, and each actor's summed decision wall at most **60,000 ms**. A failure closes the route as infeasible or integrity-stopped, not as a strength result. Passing authorizes only a new formal time-controlled panel design and does not establish superiority.
