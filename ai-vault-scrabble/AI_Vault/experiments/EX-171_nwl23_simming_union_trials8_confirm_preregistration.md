# EX-171 — confirm **EX-166** court (union + **trials=8**) vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 75, rung 13 lead confirm)

## Rationale

Long-8 **EX-166** prefix **−11.9** (95% CI **−62.8** to **+39.0**, **ambiguous**) was the best 10g mean among V1–V8. Fresh-seed confirm before ladder clear (EX-126 / EX-152 pattern).

## Court (frozen = EX-166)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 8 |
| `search_trials` | **8** |
| `search_candidate_pool` | `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` (project `.venv`) |
| Sim CGP timeout | `MACONDO_CGP_BOT_TIMEOUT_SIM=900` (retry **1200** on timeout per plan) |

## Seeds

SC-RUN: `20263301` … `20263304`; confirm prefix: `20263301` … `20263310`.

## STOP

SC-RUN mean spread ≤ **−40** → no 10g; **crushed branch** → **EX-173** backup per contingency tree.

## Gates

`classify_prefix_panel` on 10g; report **mean spread (95% CI)**.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='900'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-171-SCRUN --base-seed 20263301 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-171_scrun_20263301_4games.json --overwrite

.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-171 --base-seed 20263301 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-171_nwl23_simming_union_trials8_confirm_20263301_10games.json --overwrite
```
