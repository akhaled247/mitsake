# External opponent benchmarks

Open-source engines are **opponents and test harnesses only** — no importing Quackle, Macondo, or BestBot source into this repo.

## Pinned references (P2.1 / EX-042)

| Opponent | Version / commit | Lexicon (target) | Status |
| --- | --- | --- | --- |
| Macondo | `14c080b57608` / runtime **v0.13.8** | **NWL23** (`NWL23.kwg` + `NWL23.klv2` via `vendor_macondo_nwl23_data.py`); ENABLE1 legacy for rust parity fixtures | NWL23 full CGP smoke **PASS** (2026-10-18); ENABLE ladder wins non-transferable (**D-NWL23-SUPERSEDE**) |
| Quackle | `35e11bb21a3b` (2026-10-13; vault review) | **NWL23**, temporary DAWG/GADDAG from Mitsake's attributed text list | S3 spike remains historical; M627 feasibility failed its clock gate, panel seeds retired unused |

Owner may substitute a **release tag** built from the Macondo commit above; record the tag string in artifact JSON `opponent_version`.

Quackle remains an external opponent/test harness only. M627's pinned Toronto cross-engine study stopped at feasibility: its generated temporary NWL23 dictionary and scored/legal adapter passed, but the patched Toronto profile exceeded the 2.1-second tolerance in four of four fresh clock smokes. The panel was not run and its reserved seeds were retired unused. The source-level dispatch patch and diagnostic artifacts remain external research only; this failure does not alter the NWL23 Macondo ladder or its promotion gate.

## Protocol notes

- Record opponent version, lexicon, clock/limit settings, hardware, workers/budgets, **game-total thinking time**, and seed or game file mapping.
- Results JSON lives under `ai-vault-scrabble/AI_Vault/experiments/bench-external/`.
- HeuristicAgent / `BENCH-champion_vs_heuristic_*` ([`benchmark-seeds.md`](benchmark-seeds.md)) is an **internal regression guardrail**, not the adoption or leadership court.

## Courts (do not conflate)

- **Regression guardrail:** frozen **`heuristic`** (held-out panel `base_seed=20261601`, 40 games, and later paired pre-screens). KEEP may retain an opt-in candidate for external evaluation; it does **not** promote champion defaults.
- **External strength court:** pinned **Macondo SIMMING** / ladder (and other serious engines) with matched rules, lexicon, hardware, workers, and total-time accounting. Ladder inventory below is **v0.13.8**. Efficiency / SIMMING integration work uses pinned **v0.13.9** source and binaries (see `docs/plan/mitsake-integration-efficiency-gap-matrix.md` and experiment artifacts). Do not relabel a v0.13.8 ladder result as a v0.13.9 efficiency result, or the reverse.

## S4 Macondo ladder (`LADDER_ORDER`)

Pinned **Macondo v0.13.8** `BotRequest.BotCode` inventory (**ladder reference**, not the v0.13.9 efficiency pin). **Climb order** is CGP-oracle feasible rungs only (see `scrabble_engine/macondo_opponents.py`).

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
