# M1194 Macondo v1.0.8 persistent local bridge smoke

**Scope: single-game protocol and latency smoke only.** M1193 passed both seats through a fresh Python process per action, at roughly 3 seconds per action because every invocation imports and parses the lexicon. M1194 tests an opt-in loopback worker that loads the lexicon once; Macondo still invokes a small local client per turn.

Launch one worker bound only to `127.0.0.1`, then run one unpaired NWL23 Macondo v1.0.8 game at development seed `118500608` with HASTY_BOT p1 and Mitsake CUSTOM_BOT p2. Use one Macondo thread and 1 candidate × 1 trial. Worker and client stay on the same machine; no network/cloud access is part of the route. Keep separate output and action trace. Stop at the first nonzero exit or bridge error; no retry. Do not open or compare game outcomes. Record exit status, Macondo turn count for each seat, bridge action count, player index, action errors, and bridge-side elapsed milliseconds. This development seed must not enter the official benchmark registry.

Plumbing pass requires successful process exit, a completed game, one trace row per reported custom turn, all rows assigned to p2/index 1, zero errors, and finite nonnegative per-call timings. Latency is descriptive and cannot establish strength or fair-clock suitability. This test does not exercise paired mode, other seats, or champion behavior.
