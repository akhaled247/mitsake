# M753: worker-matched exploratory games against Macondo SIMMING

**Purpose:** complete the first exploratory competitive screen after M752. **Status:** preregistered before official seed reservation and game launch. **No promotion or confirmation claim is permitted.**

## Question

Does the M752 16-worker native parallel-rollout package show competitive signal against the pinned Macondo v0.13.9 rung-13 `SIMMING_BOT`, and what wall/CPU budget does each package use in whole games?

## Frozen treatment and opponent

- Mitsake package: exact M752 16-worker opt-in setting; `search_parallel_rollouts=True`, legacy fixed root policy, `rollout_depth=2`, 12 equity/score-union parameter, 8 trials per root, 6,000 ms rollout cap, NWL23, exact-endgame threshold 6. Preserve all other current SearchAgent defaults. Set `MITSAKE_SEARCH_PARALLEL_WORKERS=16` in the runner process. No production default changes.
- Opponent: `.tools/macondo-cgp-bot-v0.13.9.exe`, bot `SIMMING_BOT`, NWL23, standard pinned Stop99 and endgame/pre-endgame dispatch, 16 worker threads from `runtime.NumCPU()` on this host. No patched opponent and no watchdog/config override beyond the helper's existing timeout wrapper.
- Same Windows host and installed Mitsake native extension for every game. Record 16 logical CPUs, exact source/binary/lexicon/data hashes, helper child CPU, Mitsake parent CPU, per-game wall, and per-decision Mitsake wall. Startup and IPC remain included in game/helper wall.
- Seat-swap pairs preserve each player's initial rack and use the same game seed. This reduces opening/rack imbalance, but later draws may diverge after different actions; paired seeds do not imply common random numbers after divergence.

## Cohort and containment

- Four seed clusters: official Macondo seeds 20297180–20297183, two adjacent games per seed with reversed engine seats (8 scheduled games total).
- Run one two-game cluster per collector process. Stream its turn trace to disk. A helper/collector failure retires that cluster, preserves its partial protocol record without strength analysis, and does not block later preregistered clusters. Never retry or replace a cluster.
- Hard operational watchdog: 600 seconds for an individual helper call and 1,800 seconds for a two-game cluster. Any hit is a cluster failure; no partial score enters the competitive summary.
- Seeds are reserved as one one-shot block. After the first cluster invocation, retire the entire block, including unused seeds. The next fresh official Macondo seed after the block is 20297184.

## Outcomes and interpretation

Capture completed-game spread and W/D/L, paired-cluster spread (mean of two seat-swapped games), per-game wall, per-cluster parent CPU and summed Macondo helper CPU, completed Mitsake decisions, Mitsake decision wall distribution, depth-2 fallback/cap-hit counts, legal-move integrity, and process failures.

This is an exploratory four-cluster screen. Report all observations and uncertainty descriptively. Do not tune on these games, treat a positive mean as supported superiority, or select a final budget from this cohort. No repeated peeking or seed replacement. If runtime is stable and results justify another step, freeze the package and decision before reserving independent confirmation seeds.

## Falsification and stop conditions

- Any illegal move, state-hash mismatch, incomplete helper response, seed mismatch or corrupted cluster invalidates that cluster; preserve the failure and do not count its partial outcome.
- If the 16-worker profile repeatedly hits the registered 6-second cap, its actual fallback/cost profile is part of the result and must not be hidden by increasing the cap.
- If fewer than two complete clusters finish, report feasibility only; competitive direction is not interpreted.
- The mission's eventual success criterion remains supported competitive superiority and supported game-total thinking-time ratio below one on fresh independent clusters. M753 cannot pass that criterion.

## Reproduction

Build/validation prerequisite and source freeze: `M-752_implementation_freeze.json`. Run one cluster at a time with `mitsake/scripts/m753_run_cluster.py`; each cluster writes its own panel JSON, turn stream, console log, and process CPU record under `AI_Vault/experiments/M-753_data/`.
