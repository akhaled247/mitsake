# M1368 preregistration — Macondo v1.0.8 SIMMING rung

**Status:** prospectively registered before any M1368 games. No outcomes or game data have been viewed. This tests the unchanged current champion and cannot promote or change defaults.

## Question and court

Does the current Mitsake champion clear the Macondo SIMMING rung under matched NWL23 rules and actor clocks? The opponent is the pinned Macondo Zig v1.0.8 `automatic.GameRunner`'s `SIMMING_BOT`, not the helper-incompatible v0.13.8 common-word bot and not a relabeled `go auto` result.

## Frozen match configuration

- Macondo module: `github.com/domino14/macondo v1.0.8`; executable/data from `.tools/macondo-v1.0.8/unpacked/`.
- Opponent: `SIMMING_BOT`, `SimStopCap=2000ms`, `SimPlayCap=10000`; no inference bot, cloud service, GPU, or alternative model endpoint.
- Mitsake: current `champion-guarded-legacy-depth1`, 6 candidates × 4 trials, Rust backend, max-score reply evaluation, legacy utility, score-sacrifice guard enabled, exact endgame enabled. Only the `MITSAKE_SEARCH_PARALLEL_WORKERS=1` runtime setting is used so both engines use one search worker.
- Both sides have a 2,000ms actor decision deadline; strict audit limit 2,050ms per decision. The Mitsake adapter reserves 20ms and enables cooperative move-generation deadlines. Record every decision wall and sum it per side/game. Report process/panel wall separately.
- Same local Windows host, NWL23 lexicon, English tile distribution, standard board, WESPA-double ending, and seeded 7-tile initial draw. M1368 smoke and main use fresh registered seed clusters. Seat swaps pair each seed; inference clusters by seed.
- 20 main seed clusters = 40 seat-swapped games. Each arm is the same frozen current champion against the named SIMMING configuration; no between-arm policy change. Progress, turns, GCG, and final per-game scores are flushed locally.

## Gates and analysis

Primary ladder clear: Mitsake mean spread at least **+8 points** and the seed-cluster two-sided 95% bootstrap lower bound above zero. W/D/L, spread interval, game-total thinking time, turn-clock maximums, and resource settings are mandatory supporting reports. Use a fixed 20,000-resample cluster bootstrap with seed 13680001. Do not change the gate after results.

Integrity failure (illegal replay, wrong lexicon/configuration/seat, incomplete output, or any decision above 2,050ms) stops outcome analysis; preserve partial records and leave main seeds invoked-retired. If the gate fails, the rung remains uncleared. No result from this panel promotes a champion default.

## Seed lifecycle

- Smoke: seed 20303106, one seat-swapped cluster/two games, blind integrity/configuration/clock audit only; outcomes remain unopened.
- Main: 20303107–20303126, 20 fresh clusters/40 games, one invocation only after smoke audit, source/assets freeze, and absent-output preflight. Mark INVOKED_RETIRED immediately before the first game. Consume only after both seat-swapped games per cluster, independent replay/clock audit, and summary succeed.

The local NWL23 KWG and all lexicon-dependent data stay on this machine. No NASPA contact or external lexicon transfer.
