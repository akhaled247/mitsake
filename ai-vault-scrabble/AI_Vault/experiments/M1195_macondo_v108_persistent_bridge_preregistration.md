# M1195 Macondo v1.0.8 persistent local bridge smoke

**Scope: single-game protocol and latency smoke only.** M1193 passed both seats through a fresh Python process per action, at roughly 3 seconds per action. M1194 stopped before server startup due to a script-path resolution error. M1195 runs from the `mitsake/` working directory and uses an opt-in worker bound only to loopback.

Launch one worker on `127.0.0.1`, then run one unpaired NWL23 Macondo v1.0.8 game at development seed `118500609` with HASTY_BOT p1 and Mitsake CUSTOM_BOT p2. Use one Macondo thread and 1 candidate × 1 trial. Keep separate output and action trace. Stop at the first nonzero exit or bridge error; no retry. Do not open or compare game outcomes. Record exit status, Macondo turn count for each seat, bridge action count, player index, action errors, and bridge-side elapsed milliseconds. This development seed must not enter the official benchmark registry.

Plumbing pass requires successful exit, a completed game, one trace row per reported custom turn, all rows assigned to p2/index 1, zero errors, and finite nonnegative per-call timings. Latency is descriptive and cannot establish strength or fair-clock suitability. This does not exercise paired mode, other seats, or champion behavior.
