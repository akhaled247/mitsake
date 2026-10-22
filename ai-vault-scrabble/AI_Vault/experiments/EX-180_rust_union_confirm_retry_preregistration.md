# EX-180 — confirm retry (rust union EX-178 court) vs `macondo-simming`

**Preregistered:** 2026-10-21 (session 77, post M-79; owner brief: strength retry on fresh seeds)

## Hypothesis

Rust union depth-2 court (**EX-178**) improved confirm mean to **+21.9** on `20263351+` but remained **ambiguous**; fresh block **`20263391+`** may yield **`significant_win`** without court change.

## Court (frozen EX-178 / EX-166)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | 2, ms cap **1200**, k **8**, trials **8**, `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` (release native build) |
| Sim timeout | `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` |

## Seeds

SC-RUN: `20263391` … `20263394`.  
Confirm 10g if SC-RUN mean **> −40**: `20263391` … `20263400`.

## STOP

SC-RUN mean ≤ **−40** → crushed; no 10g.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-180-SCRUN --base-seed 20263391 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-180_scrun_20263391_4games.json --overwrite

.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-180 --base-seed 20263391 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-180_nwl23_rust_union_confirm_20263391_10games.json --overwrite
```
