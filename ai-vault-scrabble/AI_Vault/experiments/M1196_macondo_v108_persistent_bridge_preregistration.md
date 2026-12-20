# M1196 Macondo v1.0.8 persistent local bridge smoke

**Scope: single-game protocol and latency smoke only.** M1193 passed both seats through a fresh process per action at about 3 seconds/action. M1194 stopped before launch due to a script path resolution error. M1195 started the worker but Macondo split an absolute Windows client-trace argument. M1196 writes traces in the worker and omits client trace arguments.

Launch a worker bound only to `127.0.0.1`, then run one unpaired NWL23 Macondo v1.0.8 game at development seed `118500610` with HASTY_BOT p1 and Mitsake CUSTOM_BOT p2. Use one Macondo thread and 1 candidate × 1 trial. Keep a separate worker trace and output directory. Stop at the first nonzero exit or bridge error; no retry. Do not open or compare game outcomes. Record exit status, Macondo turn counts, bridge action count, player index, errors, and worker elapsed milliseconds. This development seed must not enter the official benchmark registry.

Plumbing pass requires successful exit, a completed game, one worker trace row per reported custom turn, all rows assigned to p2/index 1, zero errors, and finite nonnegative per-call timings. Latency is descriptive and cannot establish strength or fair-clock suitability. This does not exercise paired mode, other seats, or champion behavior.
