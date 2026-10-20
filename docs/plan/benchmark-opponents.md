# External opponent benchmarks

Open-source engines are **opponents and test harnesses only** — no importing Quackle, Macondo, or BestBot source into this repo.

## Pinned references (P2.1 / EX-042)

| Opponent | Version / commit | Lexicon (target) | Status |
| --- | --- | --- | --- |
| Macondo | `14c080b57608` / runtime **v0.13.8** | **NWL23** (`NWL23.kwg` + `NWL23.klv2` via `vendor_macondo_nwl23_data.py`); ENABLE1 legacy for rust parity fixtures | NWL23 full CGP smoke **PASS** (2026-10-18); ENABLE ladder wins non-transferable (**D-NWL23-SUPERSEDE**) |
| Quackle | `35e11bb21a3b` (2026-10-13; vault review) | ENABLE-fair TBD (Collins/NASPA binaries in tree) | **S3 spike HALT** — no binary in `.tools/`; see `AI_Vault/experiments/EX-S3-Q_quackle_spike.md` (**D-S3-Q**) |

Owner may substitute a **release tag** built from the Macondo commit above; record the tag string in artifact JSON `opponent_version`.

## Protocol notes

- Record opponent version, lexicon, clock/limit settings, and seed or game file mapping.
- Results JSON lives under `ai-vault-scrabble/AI_Vault/experiments/bench-external/`.
- Compare only after internal held-out baseline exists (`BENCH-champion_vs_heuristic_*` on seeds in [`benchmark-seeds.md`](benchmark-seeds.md)).

## Internal reference

Until external runs exist, the reference opponent for adoption is **`heuristic`** on the held-out panel (`base_seed=20261601`, 40 games).

## S4 Macondo ladder (`LADDER_ORDER`)

Pinned **Macondo v0.13.8** `BotRequest.BotCode` inventory. **Climb order** is CGP-oracle feasible rungs only (see `scrabble_engine/macondo_opponents.py`).

| Rung | Opponent id | `BotCode` | CGP oracle | Status |
| --- | --- | --- | --- | --- |
| 1 | `macondo-hasty` | `HASTY_BOT` | `cgp_hasty_move.lua` (`gen` + `#1`) | **CLEARED** ENABLE (EX-049); NWL23 formal court → `macondo-hasty-cgp` (**D-NWL23-HASTY-ORACLE B**) |
| 1b | `macondo-hasty-cgp` | `HASTY_BOT` | `macondo-cgp-bot` (`BestPlay`) | NWL23 formal rung 1 — **EX-099** |
| 2 | `macondo-no-leave` | `NO_LEAVE_BOT` | `macondo-cgp-bot` | **CLEARED** ENABLE (EX-051); NWL23 formal **EX-126** (court equity-static) |
| 3 | `macondo-hasty-plus-eg` | `HASTY_PLUS_ENDGAME_BOT` | — | **SKIP** — upstream `eliteBestPlay` nil simmer (**D-S4-HPEG**); climb continues at rung 4 |
| 4–17 | `macondo-level1-common` … `macondo-fast-ml` | `BotCode` enum | `macondo-cgp-bot` | **Bridge wired** — smoke `validate_macondo_cgp_all_bots.py` |
| 18 | `macondo-elite` | `SIMMING_BOT` (shell elite ≈ sim) | `macondo-cgp-bot` | **Bridge wired** — long timeout (600 s default) |

All CGP-bot ids: `--macondo-opponent <id>` on `ex043_macondo_panel.py`. Simming opponents: set `MACONDO_CGP_BOT_TIMEOUT_SIM` if needed.

Harness: `scripts/ex043_macondo_panel.py --macondo-opponent <id>`. Ladder driver: `scripts/s4_macondo_climb.py`.

**POMDP note:** Without a per-position policy oracle π_o(s), ladder spread is **not identifiable** for that bot — same issue as evaluating against an opponent you cannot simulate in an MDP.
