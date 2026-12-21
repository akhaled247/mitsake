# M1088 official-table MAGPIE panel with pre-game startup recovery

**Prospective registration, frozen before reservation.** M1088 repeats the original M1084 official-table design with the clock-bounded champion. M1087's block remains `INVOKED_RETIRED`; its partial results are excluded. The M1087 stop occurred in a live `simulate` command, after successful constructor handshake. Startup retries in M1088 apply only before any game decision and do not address or retry a live search timeout.

## Opponent, assets, host

- MAGPIE v0.2.0 Windows x64, source `ee66d1627a30082281916c3d7d90c05f67689d8f`, executable SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`.
- Official MAGPIE-DATA commit `130416c41b961a4b31550d5796867517630aae16`, version 20260925, English table, 397,459 bytes, SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`. Training domain is CSW24; games use NWL23. This domain shift is disclosed. No NWL23 data leaves the host.
- Local NWL23, English distribution, WESPA rules. Windows 11 Pro build 26200; AMD Ryzen 7 PRO 8840HS, 8 cores/16 logical processors; 27.7 GiB visible RAM; Python 3.13.14. Both engines use four workers.

## Frozen 40-cluster design

- 40 fresh clusters / 80 games, seeds **20301721–20301760**, each in MAGPIE seat order 1 then 0. Arms remain the production champion defaults (native depth 1, six candidates, four trials, legacy/max-score) against MAGPIE v0.2.0. No champion-default or adoption change.
- Each side retains the same **60,000 ms cumulative choose-wall allowance per game**. Champion's existing budget remains `max(1 ms, 60,000 ms - prior charged choose-wall - 50 ms)`. MAGPIE's search policy remains 0.35 s simulation and 1.0 s exact cap, with the existing +5 s response watchdog. No worker, clock, search, or analysis criterion changes.
- Primary: MAGPIE match-point rate (win 1/draw 0.5/loss 0) and paired seed-cluster bootstrap 95% CI for rate and delta from 0.5, 20,000 resamples, analysis RNG seed 1084. Supporting: signed mean spread/game with cluster bootstrap CI, forfeits, actual charged wall and workers. No interim stopping or replacements. This remains exploratory; no promotion.

## Startup and integrity policy

- Before game decisions, issue a dedicated version handshake with a **10 s setup-only timeout**. Persist `opponent_startup` attempt-started/ready/failed events before writing `game_start`; setup time stays excluded from both players' charged decision clocks.
- Allow at most **two total startup attempts**. A retry is allowed only after `_stop_and_reap` confirms the failed child has exited (`poll()` returns an exit code). If exit cannot be confirmed, abort without another spawn. This mechanism runs only in construction, before any game decision.
- A timeout in `choose()` after a game decision begins never restarts MAGPIE or retries the command. It aborts the frozen panel; the full seed block remains `INVOKED_RETIRED` and no result inference is made. Search caps and the live-search watchdog remain unchanged.
- Persist public decision-start views and completed action/search provenance. Audit each game before continuing; require legal complete games, both seats for each seed, public-state privacy, clock reconciliation, nonempty-bag positive completed MAGPIE iterations, and finished exact empty-bag MAGPIE results using public deduction only. Any failure stops once; no retry/reuse. Consume only after all 80 games, final audits, and summary succeed.

## Preflight and frozen hashes

- Adapter tests: **13 passed**, covering delayed startup readiness, retry after confirmed dead process, refusal to retry without exit proof, retry limit, and no restart after live-search timeout. Panel runner CLI and synthetic cluster/summary JSON round-trip passed without games.
- Real no-game MAGPIE version handshake passed on one attempt in 87.958 ms; orderly close was confirmed with exit code 0. Artifact `M1088_magpie_startup_preflight_final.json`.
- Agent source `mitsake/scrabble_engine/agents.py`: `ff5540bafbae9a5073661c71a3a73518d0300e79eb72de848a9208991012d7eb`.
- Adapter `mitsake/scripts/m1083_magpie_feasibility.py`: `30d50cbb432ad2976f4ddf197a96b8c00f24bc9d8cb62edebbe5669144d7a4fa`.
- Panel runner `mitsake/scripts/m1084_magpie_strength_panel.py`: `7ef0d687348c6f5861c7c3d3f4e4d4d13d951b0c0c9558345b47c4713e5ab9f0`; its recorded panel identity is M1088.
- Baseline checkout `b5f148c62e322123b202982dde2fb230f759c6cd` plus these frozen dirty-tree source hashes.

After reservation and final output-collision check, invoke once with base seed 20301721 and 40 clusters. Durable outputs: `M1088_magpie_progress.jsonl`, `M1088_magpie_cluster_progress.jsonl`, and `M1088_magpie_summary.json`. M1038 remains `RESERVED_NOT_INVOKED` and untouched.
