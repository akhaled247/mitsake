# M1207 Macondo v1.0.8 paired clock preflight after actor-order fix

M1206 stopped on `GCG actor order mismatch: expected=0, got=1` in the seat-swapped game. Source correction initializes replay from the first logged actor, then requires the next actor to equal the named custom player. The focused adapter suite passed 7 tests, including a player-2 opening case. This is a new prospective seedless validation, not a retry of M1206.

Run one Macondo game pair (two seat-swapped games) at development seed `118500619`, one thread, NWL23/English, SIMMING_BOT (`minSimPlies=2`) vs Mitsake CUSTOM_BOT (6 roots × 4 depth-one trials), with `gamePairs=true`, persistent loopback bridge, and independent 60,000 ms cumulative decision-wall banks. Instrumented Macondo source v1.0.8 commit `47c8c952c477f90d117659651773e526d16bb69e`, binary SHA-256 `83D537502A05945D050DE8D85196DB2676E108EA40E5C0C894B2504BC90E49C3`.

PASS requires exit 0, both games complete, valid continuous clock records under both 60s banks, bridge action records matching all CUSTOM_BOT timing rows across both seats, zero errors. Do not inspect outcome fields. Stop on first failure. No strength inference.