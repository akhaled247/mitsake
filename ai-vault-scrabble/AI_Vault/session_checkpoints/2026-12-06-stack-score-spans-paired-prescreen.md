---
title: stack-score-spans paired 40-game screen complete; keep FAIL on throughput CI
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans paired pre-screen

Sole Cursor agent. Exact prereg command; no `--overwrite`; no source/criteria edits; no root `benchmark.py`; no commit/reset.

## Command

`mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-stack-score-spans-candidate.zip --base-seed 20298475 --games 40`

Exit **0**. Stderr empty. Elapsed **1450678** ms.

## Seed lifecycle

Runner: **RESERVED_NOT_INVOKED** → **INVOKED_RETIRED** (before first arm) → **CONSUMED** after both arms + summary. Supplemental **20298515–20298554** still **RESERVED_NOT_INVOKED**. Next unused official seed **20298555**.

## Results

- Moves/Sec geometric ratio **1.0685684438088334**, 95% CI **[0.9720568781933648, 1.1746622494212662]** (primary lower > 1.00 **FAIL**; CI includes 1).
- Game-wall geometric ratio **0.9891408694999347**, 95% CI **[0.9797851674843755, 0.9985859065688392]** (upper < 1.00 **PASS**).
- Outcome/spread identity **40/40** (all `outcome_delta`/`spread_delta` 0).
- score_rate **0.5** both arms (20-0-20); 95% CI **[0.3380551743037402, 0.6619448256962598]**. Mean spread **+16.575**, 95% CI **[−19.24841714753728, +52.39841714753727]** (heuristic, not Macondo).

Keep **FAIL** (primary throughput CI includes 1). Working-tree `score.rs` not reverted here (owner: no reset). No promotion. No root harness.

## Artifacts

`experiments/BENCH-paired-prescreen-20298475.json` (+ `_40games_baseline.json`, `_40games_candidate.json`).
