---
name: opponent-analysis
description: >-
  Pin and interpret Macondo/Quackle/MAGPIE opponents without importing their
  source. Use when choosing BotCode, helper version, lexicon assets, CGP
  oracle, SIMMING vs elite, or comparing thinking-time accounting. Do not use
  to copy opponent engines into mitsake/ or to treat ENABLE ladder wins as
  NWL23 results.
---

# Opponent analysis (harness only)

Open-source engines are **opponents and test harnesses**. Reimplement documented methods or call the binary; **do not** copy Macondo/Quackle/MAGPIE source into this repo. Provenance belongs in the gap matrix / prereg (`research-to-implementation`).

## Pins (`docs/plan/benchmark-opponents.md`)

| Opponent | Pin | Notes |
| --- | --- | --- |
| Macondo ladder | runtime **v0.13.8** / commit `14c080b57608`; helper `.tools/macondo-v0.13.8` | `ex043` default `--macondo-dir` |
| Macondo efficiency/SIMMING | **pinned v0.13.9** (release commit recorded as `8a2a24b` in TASK) | Do not mix with v0.13.8 in one claim |
| Quackle | `35e11bb21a3b`; NWL23 temp DAWG/GADDAG from Mitsake text | M627 clock-gate fail; panel unused |

Record `opponent_version`, lexicon (`NWL23.kwg` + `NWL23.klv2` local), clock/limit, seed map. JSON under `ai-vault-scrabble/AI_Vault/experiments/bench-external/` for external panels.

Env: `MACONDO_DIR` = install root; `MACONDO_DATA_PATH` = its `data` child. Mixing them caused M503. KLV2 is **not** in git; local cache or `MITSAKE_NWL23_KLV2_PATH`. No NWL23 cloud transfer. No NASPA contact.

## Ladder (`LADDER_ORDER`)

Use `--macondo-opponent <id>` on `scripts/ex043_macondo_panel.py` / `s4_macondo_climb.py` (cwd `mitsake/`).

- NWL23 formal rung 1 is `macondo-hasty-cgp` (`BestPlay`), not lua `macondo-hasty` (`D-NWL23-HASTY-ORACLE`).
- ENABLE S4 clears **do not transfer** (`D-NWL23-SUPERSEDE`).
- Rung 3 `macondo-hasty-plus-eg` SKIP (`D-S4-HPEG`).
- Rung 18 elite ≈ `SIMMING_BOT` via CGP bot; long timeout (`MACONDO_CGP_BOT_TIMEOUT_SIM`). Shell elite ≠ a free-form unpinned binary.
- Without a per-position policy oracle, ladder spread is **not** an identifiable π_o(s).

Read live rung status from TASK/AGENT_CURRENT / named S4 file on demand — do not bootstrap the experiment vault.

## Fair comparison

Freeze binary, helper config, lexicon/rules, hardware, **worker count**, and **game-total thinking time**. Watchdog ≠ thinking time. Adaptive budgets OK; do not enforce a per-move ratio vs hypothetical opponent moves. Seat swaps; cluster inference; development vs fresh confirmation.

Whether a Macondo panel may run is decided by `TASK.md` / `AGENT_CURRENT.md`, not this skill. Inspect pinned source **read-only** for gap work. Do not launch helpers for matches unless those files authorize games.

Matches: `match-experiment`. Strength metrics: `engine-strength`. Heuristic opponent: `engine-performance`.
