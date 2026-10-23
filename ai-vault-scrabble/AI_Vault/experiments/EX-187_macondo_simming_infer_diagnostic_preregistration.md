# EX-187 — EX-182 court vs `macondo-simming-infer` (diagnostic)

**Preregistered:** 2026-10-22 (session H / M-97)

## Hypothesis

Belief-state simming (`macondo-simming-infer`) may differ from rack-sampling `macondo-simming` on the same frozen union court — **diagnostic only** (not rung 13 ladder clear).

## Court

Frozen **EX-182** (rust union depth-2, k=12, trials=8, ms=1200, `equity_score_union`, `max_score` reply).

**Single knob:** opponent id → `macondo-simming-infer`.

## Seeds

SC-RUN: `20263471` … `20263474` (4g). STOP mean ≤ **−40** (no follow-up panel).

## Environment

```text
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

## Command

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-187-SCRUN --base-seed 20263471 --games 4 --macondo-opponent macondo-simming-infer --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-187_scrun_20263471_4games.json --overwrite
```
