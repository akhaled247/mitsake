# M1245 — Macondo v1.0.8 elite strength baseline

Status: prospectively registered; no games invoked. Run only after M1243's fixed fit and one-shot held-out gate have terminated, and after the source freeze and seedless panel preflight pass. The target is Macondo's `go auto` elite search, not its separate `macondo-tf` ML autoplayer. Model inference evidence in M1244 is out of scope here.

## Question and scope

Does the current Mitsake champion-policy SearchAgent earn more match points than Macondo Zig v1.0.8's elite `go auto` search at matched one-second per-decision clocks on NWL23? This is a baseline strength panel, not a candidate comparison or champion-promotion route.

## Frozen matchup

- Mitsake: validated champion policy `champion-guarded-legacy-depth1`, Rust backend, 6 candidates × 4 trials, rollout depth 1, `legacy` utility and `max_score` reply evaluation. Use the live tree's exact source and compiled-extension hashes from the M1245 source-freeze manifest; do not imply this dirty tree's Git HEAD alone identifies the engine.
- Macondo: official `macondo-zig.exe` v1.0.8, SIU 0.3 `go auto` (elite sim / pre-endgame / endgame), one `Threads` worker. Do not set `Model`; `go auto` does not use the optional value net.
- Rules and lexicon: local Mitsake WESPA game rules and local NWL23 for both engines. Source word list SHA-256 `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`; local Macondo KWG SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba`.
- Clock: 1,000 ms per decision for each engine. Mitsake uses cooperative move-generation deadlines and one native worker; Macondo uses SIU `movetime 1000` and one worker. Use `--search-warmup-native`; preload Macondo's local NWL23 word map before the first decision clock. Record each side's end-to-end decision-wall sum per game. The clock boundary includes CGP conversion, protocol I/O and move parsing, and excludes process startup and preloading.
- Hardware: AMD Ryzen 7 PRO 8840HS, Windows ProductName `Windows 10 Pro` with OS build 26200 as reported locally, CPU only. Pin the runtime and binary hashes in the source-freeze manifest. No cloud or GPU.
- Seats and sample: 100 paired seed clusters / 200 complete games. Adjacent games share the exact seed and reverse engine seats; preserve each engine's starting rack across the seat swap. Use seed block `20302211–20302310` exactly once.

## Outcomes and analysis

Primary outcome: Mitsake match points per game (win 1, draw 0.5, loss 0), averaged within each two-game seed cluster. Report W/D/L, the mean match-point rate, and a two-sided 95% percentile bootstrap interval over the 100 clusters, 20,000 resamples using NumPy `default_rng`, analysis seed `124503001`. A superiority claim requires the interval's lower bound to exceed 0.5.

Supporting outcomes: mean score spread and its two-sided 95% cluster-bootstrap interval; both engines' game-total decision-wall distributions, means, and ratio; worker, clock-overrun and process telemetry. Report all games and clusters. Do not substitute spread or speed for the primary win/draw/loss result. This panel cannot promote or change the champion.

Integrity gate: every game must complete with legal actions, exact seed/seat mapping, no missing score or clock fields, and all individual decision-wall times at or below 1,100 ms. Any integrity or clock failure invalidates the panel for strength inference. Inspect outcomes only after all 200 games and the independent summary audit complete.

The independent audit is `mitsake/scripts/m1245_macondo_elite_audit.py`. It checks the durable complete seed schedule, exact two-seat mapping, per-turn board/score continuity, final score agreement, both game-total clocks against per-turn records, every decision's 1,100 ms bound, stable initial rack/bag fingerprints across seat swaps, panel policy/clock/worker fingerprint, and full game coverage. It emits no strength summary if any integrity check fails. The registered panel output and fsynced progress/turn JSONL are its inputs.

## Durable progress and interruption policy

The panel writes fsynced progress records for the panel header, complete seed schedule, each game start, each complete game row, and each game error. The turn JSONL records actual SIU move, deterministic SIU seed, configured budget and decision provenance. If the process stops or any game errors, do not resume, retry, replace, or reuse any seed. Keep the whole block `INVOKED_RETIRED`; preserve progress and turn files; report the number of complete games and do not make a strength inference. This recovery rule is fixed before invocation.

## Invocation freeze

Before the first game, verify the M1245 source-freeze manifest, Macondo binary and local data hashes, the exact one-worker/one-second options, clean output paths, and seed registry row. Mark the row `INVOKED_RETIRED` before the first arm. Use the `ex043_macondo_panel.py` SIU route with 200 games, seat swaps, rack preservation, native warm-up, cooperative SearchAgent deadlines, turn JSONL, and durable progress JSONL. No invocation has occurred.
