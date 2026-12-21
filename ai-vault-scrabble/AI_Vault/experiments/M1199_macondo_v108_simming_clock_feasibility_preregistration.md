# M1199 Macondo v1.0.8 SIMMING clock feasibility

**Scope: one-game seedless protocol and timing feasibility only.** M1196 established the persistent custom bridge against HASTY_BOT; M1197/M1198 found no extra root-utility gain from more depth-one trials or a score-diverse root pool. M1199 checks whether the current 6-candidate × 4-trial engine can complete a game against Macondo v1 SIMMING while both actors' actual decision wall stays within 60 seconds.

## Pinned route

Build Macondo source tag v1.0.8 (`47c8c952c477f90d117659651773e526d16bb69e`) with one instrumentation-only addition in `automatic.GameRunner.PlayBestTurn`: log player index and elapsed wall around the existing `BestPlay` call. No search, bot, game, or timeout logic may change. Record the exact patch and binary hash. Use the official v1.0.8 local NWL23 data and the M1194 persistent loopback worker.

Run exactly one unpaired NWL23 game at development seed `118500611`, one Macondo game thread: Macondo `SIMMING_BOT` p1 (`minSimPlies=2`, `simThreads=1`), Mitsake `CUSTOM_BOT` p2 (six equity roots, four depth-one trials). Trace every worker action and every Macondo `BestPlay` duration. Stop at the first nonzero exit or worker error; no retry. Do not inspect winner, score, spread, or game outcome. The development seed is not an official benchmark seed.

## Feasibility gate

Require exit zero, a completed game, equal counts of Mitsake worker actions and Macondo-reported custom turns, all custom requests assigned to p2, zero bridge errors, a Macondo timing record for every completed decision, finite nonnegative durations, and **each actor's summed decision wall ≤60,000 ms**. A failure closes the route as clock-infeasible or integrity-stopped; it is not a strength result. Passing permits only a fresh formal time-controlled panel design. It does not claim equal resource use or establish superiority.
