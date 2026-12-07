---
title: stack-score-spans dual seed reserve; both validate-only ok
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans dual reservation

Sole Cursor agent. No engine/harness source edits. No paired games. No root `benchmark.py` match. Both rows remain **RESERVED_NOT_INVOKED**. No commit/reset.

## Checks (passed before any ledger write)

- Proposed paired block exactly **20298475–20298514** (n=40); supplemental root exactly **20298515–20298554** (n=40); ranges distinct; no seed overlap.
- Lifecycle table had no matching rows (CONSUMED `20298311`/`20298315`/`20298355`/`20298395`/`20298435` only).
- Ledger remainder overlap (`ledger_overlap_error`): none for both blocks. `docs/plan/benchmark-seeds.md` did not contain `20298475` or `20298515`.
- Experiment JSON scan (`artifacts_already_use_seeds`): none for both seed sets.
- `validate_panel_seeds`: none. P0/M952: none.
- `seed_block_error` before reserve: unregistered (expected). After reserve: none for both.

## Ledger

| base_seed | games | last_seed | status |
| --- | --- | --- | --- |
| 20298475 | 40 | 20298514 | RESERVED_NOT_INVOKED |
| 20298515 | 40 | 20298554 | RESERVED_NOT_INVOKED |

Notes name prereg `BENCH-stack-score-spans-2026-12-06-20298475-preregistration.md` on the paired row only. Next unused official seed **20298555** (TASK.md / this checkpoint only; absent from the lifecycle section).

## Validate-only (read-only; no consumption)

Paired CLI: `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-stack-score-spans-candidate.zip --base-seed 20298475 --games 40 --validate-only`

- Exit **0**. `ok=true`, `validate_only=true`, `same_seed_pairing=true`, game_seeds 20298475–20298514 (n=40).
- `non_native_files_identical=true`, compared 148, `native_bytes_differ=true`, ABI `cp313-win_amd64` identical, `changed_source_inputs=["scrabble_native/src/score.rs"]`, `source_attribution=recorded`.
- Baseline zip SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`; candidate `9b2cf028d086ea12c1519dd2800ac5410955579eb2363d97d054ce441c0d06c3`.
- Named artifact paths not created (no `BENCH-paired-prescreen-20298475*.json`).

Root CLI: `mitsake\.venv\Scripts\python.exe benchmarks\benchmark.py --base-seed 20298515 --games 40 --validate-only`

- Exit **0**. `ok=true`, `validate_only=true`, game_seeds 20298515–20298554 (n=40).
- Named `BENCH-root-harness-20298515.json` and `BENCH-champion_vs_heuristic_20298515_40games.json` not created.

Post-validate lifecycle still **RESERVED_NOT_INVOKED** for both rows. No games invoked.

## Files touched

- `docs/plan/benchmark-seeds.md` (two rows)
- `TASK.md`; prereg; this checkpoint; `AGENT_CURRENT.md`
