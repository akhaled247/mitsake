---
title: compact-maxscore-dedup paired 40-game screen complete; keep FAIL on wall CI
audience: agent
agent_load: default
---

# 2026-12-06 compact-maxscore-dedup paired pre-screen

Sole Cursor agent. Exact prereg command; no `--overwrite`; no source/criteria edits; no root `benchmark.py`; no commit/reset.

## Command

`mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-compact-maxscore-dedup-candidate.zip --base-seed 20298395 --games 40`

Exit **0**. Stderr empty. Elapsed **1297832** ms.

## Seed lifecycle

Runner: **RESERVED_NOT_INVOKED** → **INVOKED_RETIRED** (before first arm) → **CONSUMED** after both arms + summary. Supplemental **20298435–20298474** still **RESERVED_NOT_INVOKED**. Next unused official seed **20298475**.

## Results

- Moves/Sec geometric ratio **1.072603378689549**, 95% CI **[1.0336313206685415, 1.1130448400423076]** (primary lower > 1.00 **PASS**).
- Game-wall geometric ratio **0.9965065378855683**, 95% CI **[0.989554686294751, 1.0035072278490496]** (upper < 1.00 **FAIL**).
- Outcome/spread identity **40/40**.
- score_rate **0.4** both arms (16-0-24); mean spread **−15.75**, 95% CI **[−48.61, +17.11]** (heuristic, not Macondo).

Keep **FAIL** (wall guardrail inconclusive). Tree `movegen.rs` not reverted here. No promotion.

## Artifacts

`experiments/BENCH-paired-prescreen-20298395.json` (+ `_40games_baseline.json`, `_40games_candidate.json`, `_results.md`).
