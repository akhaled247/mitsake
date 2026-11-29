# M751: pinned rung-13 and Mitsake decision timing baseline

**Purpose:** timing and integration feasibility only; no strength inference. **Status:** preregistered before timing calls.

## Questions

1. What are the warmed Mitsake full-decision wall and process CPU costs on identical reachable NWL23 positions?
2. What are the Macondo SIMMING helper end-to-end wall and process CPU costs on the same public positions, including process startup and data loading?
3. What worker counts and time-control/stopping behavior does each package actually use?

## Frozen setup

- Mitsake checkout: current existing workspace tree; Rust backend default; `SearchAgent` defaults 6 root candidates × 4 trials, depth 1, exact endgame enabled, 6-tile threshold. This records the current package, not a new champion assertion.
- Macondo: `.tools/macondo-cgp-bot-v0.13.9.exe`, `SIMMING_BOT`, NWL23 data under `.tools/macondo-v0.13.9/data`; machine-readable binary source/dependency metadata is captured by the collector.
- Positions: seeds 7510001–7510004 create NWL23 games; two deterministic Greedy moves per seat make each position reachable. The acting player is Mitsake seat 0. Its rack is supplied; the opponent rack is hidden in CGP. Same board/rack/scores/bag state is supplied to both decision functions.
- Each position gets three Mitsake decisions (first call separated as warmup) and one Macondo helper call. No game-strength outcome is scored.
- Wall time includes the full decision. Macondo wall includes process start, data setup and process exit. CPU is measured for the Mitsake parent process and Macondo helper process. Helper worker count follows the pinned SIMMING configuration; the collector records OS logical CPU count and source default. No affinity or timeout policy is changed.
- The four local fixture IDs are one-shot and retired after invocation. They are not Macondo match seeds and do not change the next fresh official Macondo seed (20297180).

## Outcomes and interpretation

Record per-position action, legality by applying it to a copied state, legal candidate count, wall, CPU, warm/cold distinction, helper exit, CPU count, binary/data/source hashes, and any watchdog/fallback. This N=4 baseline is a feasibility and instrumentation check only; it is not a reliable estimate of full-game totals or a strength comparison. No thresholds are tuned after seeing results. Any follow-up timing cohort gets a separate registration.

The current Macondo source inspection is pinned to the local Go module `github.com/domino14/macondo@v0.13.9` and public `v0.13.9` source. SIMMING uses `Stop99`; stopping checks occur every 128 iterations, with a hard iteration ceiling configured as 2,000 + 625 × sim plies. Default sim threads are `runtime.NumCPU()` unless `BotConfig.SimThreads` is explicitly set. Midgame default simulation depth is two plies, increasing to `unseen` at 14 or fewer unseen tiles; bag-empty and one-tile-pre-endgame paths dispatch to specialized solvers. The helper's effective config and logs are recorded alongside runtime observations.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts/m751_shared_position_timing.py --json-out ..\ai-vault-scrabble\AI_Vault\experiments\M-751_timing_results.json
```
