---
name: match-experiment
description: >-
  Run or refuse engine-vs-engine match panels (pinned Macondo, ladder, Quackle
  harness). Use when TASK or AGENT_CURRENT would start games, reserve official
  seeds, call ex043_macondo_panel.py, s4_macondo_climb.py, or any Macondo
  helper. Do not use for frozen-position diagnostics, heuristic keep/revert,
  or champion default edits.
---

# Match experiments (external games)

Primary court is **external strength** vs a **pinned** opponent with matched rules, lexicon, hardware, worker count, and **game-total thinking time**. HeuristicAgent / paired heuristic harness is a **pre-screen only**. A completed match is not a champion promotion (`champion-promotion`).

## Gate: may you run games?

Read `TASK.md`, `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, and `docs/research/METHODOLOGY.md` first.

- **Exploration / mechanism development:** explicitly labeled local diagnostic probes on frozen/public positions, local fixtures, or local diagnostic seeds are allowed when they do not disrupt active work or integrity boundaries. They do **not** need formal preregistration, statistical-power gates, production clock compliance, or official seed reservation; record provenance/cost/uncertainty under the lightweight stage templates and never call them confirmation/strength or consume official ledger blocks.
- **Official / confirmatory panels:** require a distinct authorized route in `TASK.md`/`AGENT_CURRENT.md` (or a prospective prereg route), a **new** preregistration, a **fresh** official seed block from `docs/plan/benchmark-seeds.md`, and the safeguards below. If the named slice is diagnostic-only, do not run an official/confirmatory panel or default change for it. Do not convert a closed diagnostic in place into a confirmation panel; use a materially different exploration/development route or a newly preregistered confirmation. Check the ledger for the next unused block; do not trust stale example seed numbers. Missing local Macondo/lexicon resources block only the comparison that needs them.

## Before any official/confirmatory match

1. Preregister: opponent binary/version, helper, lexicon/rules, hardware, workers, thinking-time definition, seats, n, analysis freeze, development vs confirmation split.
2. Reserve a **fresh** official block deterministically **before** the first game: `python docs/research/tools/harness_support.py seed-reserve --experiment M#### --count N --description "..."` (or the frozen experiment adapter). It appends `RESERVED_NOT_INVOKED` at the next free official seed and rejects overlaps. Game *i* uses `base_seed + i`. Advance the lifecycle with `seed-transition`: `RESERVED_NOT_INVOKED -> INVOKED_RETIRED` before first arm/smoke, then `INVOKED_RETIRED -> CONSUMED --evidence <summary-or-results-artifact>` only after both arms and summary succeed. A failed/aborted arm stays `INVOKED_RETIRED`.
3. Never reuse `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` / forbidden rows. The ledger and `seed-next` cover historical blocks; also honor explicit seed restrictions in live policy/route files. Never reuse `20298311–20298314` or `20298935–20298974`.
4. Pin `--macondo-dir` and version in the prereg. Ladder default helper is `.tools/macondo-v0.13.8`. Efficiency SIMMING work used **pinned v0.13.9**. Do not mix versions in one claim. Set `MACONDO_DIR` and `MACONDO_DATA_PATH` (data-path ≠ dir).
5. Seat swaps + cluster-aware inference. Same seed ≠ same draws after divergent play. Do not pool M753–M770 / M-958 / M-959 invalid clusters.

## Commands (cwd `mitsake/`; interpreter `.venv`)

```text
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --macondo-opponent <id> --base-seed <seed> --games <n> --json-out <path> --macondo-dir <dir>
.\.venv\Scripts\python.exe scripts\s4_macondo_climb.py --macondo-opponent <id> --base-seed <seed> --experiment-id <EX> --json-out <path>
```

`--macondo-opponent` ids: `docs/plan/benchmark-opponents.md` / `scrabble_engine/macondo_opponents.py`. Simming: `MACONDO_CGP_BOT_TIMEOUT_SIM` as needed. Helper watchdog ≠ thinking time. Record decision wall and whole-tree CPU separately.

Do not use `ex043` defaults (`--base-seed 20261711`, `--games 10`) for a new court. ENABLE ladder clears do **not** transfer to NWL23 (`D-NWL23-SUPERSEDE`). Quackle/Macondo/MAGPIE are opponents only — do not copy their source into this repo. No NASPA contact; no NWL23 cloud transfer.

Integrity failure on first broken cluster: retire the block, do not peek remaining games into a strength mean. Missing metrics fail. Report **mean spread** with **95% CI**. Prefix kill often mean spread **≤ 0** at 10 games.

Heuristic keep/revert: `engine-performance`. Strength interpretation: `engine-strength`. Opponent pins: `opponent-analysis`.
