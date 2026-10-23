# EX-185 — EX-182 court + `level5_mix` reply at depth-2 vs `macondo-simming`

**Preregistered:** 2026-10-22 (session D / M-93)

## Hypothesis

EX-164 crushed with depth-**1** + `level5_mix`. **EX-185** tests the same reply package **with** depth-2 (ply-1 reply uses level5_mix; counter ply stays max_score), frozen otherwise to **EX-182**.

## Court

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | **2**, ms cap **1200**, k **12**, trials **8**, `equity_score_union` |
| `search_reply_eval` | **`level5_mix`** (single knob vs EX-182) |
| Engine | `SCRABBLE_ENGINE=rust` allowed — depth-2 rollouts use **Python** when `reply_eval≠max_score` |

## Seeds

SC-RUN only: `20263451` … `20263454` (4g).

## STOP

SC-RUN mean spread ≤ **−40** → no 10g; log results with STOP.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-185-SCRUN --base-seed 20263451 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-185_scrun_20263451_4games.json --overwrite
```

## Gates

`classify_prefix_panel` on 4g; report **mean spread (95% CI)**.
