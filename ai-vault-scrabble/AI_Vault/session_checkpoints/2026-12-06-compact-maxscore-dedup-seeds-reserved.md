---
title: compact-maxscore-dedup dual seed reserve; both validate-only ok
audience: agent
agent_load: default
---

# 2026-12-06 compact-maxscore-dedup dual reservation

Sole Cursor agent. No engine/harness source edits. No paired games. No root `benchmark.py` match. Both rows remain **RESERVED_NOT_INVOKED**. No commit/reset.

## Checks (passed before any ledger write)

- Proposed paired block exactly **20298395–20298434** (n=40); supplemental root exactly **20298435–20298474** (n=40); ranges distinct; no seed overlap.
- Lifecycle table had no matching rows (only CONSUMED `20298311`/`20298315`/`20298355`).
- Ledger remainder overlap (`ledger_overlap_error`): none for both blocks. `docs/plan/benchmark-seeds.md` did not contain `20298395` or `20298435`.
- Experiment JSON scan (`artifacts_already_use_seeds`): none for both seed sets.
- `validate_panel_seeds`: none. P0/M952: none.
- `seed_block_error` before reserve: unregistered (expected). After reserve: none for both.

## Ledger

| base_seed | games | last_seed | status |
| --- | --- | --- | --- |
| 20298395 | 40 | 20298434 | RESERVED_NOT_INVOKED |
| 20298435 | 40 | 20298474 | RESERVED_NOT_INVOKED |

Notes name prereg `BENCH-compact-maxscore-dedup-2026-12-06-20298395-preregistration.md` on the paired row only. Next unused official seed **20298475** (TASK.md / this checkpoint only; absent from the lifecycle section).

## Validate-only (read-only; no consumption)

Paired CLI: `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-compact-maxscore-dedup-candidate.zip --base-seed 20298395 --games 40 --validate-only`

- Exit **0**. `ok=true`, `validate_only=true`, `same_seed_pairing=true`, game_seeds 20298395–20298434 (n=40).
- `non_native_files_identical=true`, compared 148, `native_bytes_differ=true`, ABI `cp313-win_amd64` identical, `changed_source_inputs=["scrabble_native/src/movegen.rs"]`, `source_attribution=recorded`.
- Baseline zip SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`; candidate `9e861eba04752429e90e1b462ba37997e3f6a2ec8ac7a65d4e6ead6b7b42f950`.
- Named artifact paths not created (no `BENCH-paired-prescreen-20298395*.json`).

Root CLI: `mitsake\.venv\Scripts\python.exe benchmarks\benchmark.py --base-seed 20298435 --games 40 --validate-only`

- Exit **0**. `ok=true`, `validate_only=true`, game_seeds 20298435–20298474 (n=40).
- Named `BENCH-root-harness-20298435.json` and `BENCH-champion_vs_heuristic_20298435_40games.json` not created.

Post-validate lifecycle still **RESERVED_NOT_INVOKED** for both rows. No games invoked.

## Files touched

- `docs/plan/benchmark-seeds.md` (two rows)
- `TASK.md`; prereg; this checkpoint; `AGENT_CURRENT.md`
