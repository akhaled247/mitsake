# EX-178 — rust union depth-2 SC-RUN vs `macondo-simming`

**Preregistered:** 2026-10-20 (session 76, post M-70 rust union wire)

## Hypothesis

Wire `equity_score_union` into rust `search_choose_depth2` so EX-166 court completes depth-2 under cap more often; SC-RUN spread vs session 75 EX-171 baseline (~**−15.0** on SC-RUN).

## Court (frozen EX-166)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | 2, ms cap **1200**, k **8**, trials **8**, `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` |
| Sim timeout | `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` |

## Seeds

SC-RUN only: `20263351` … `20263354`.

## STOP

Mean ≤ **−40** → crushed; no 10g.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-178-SCRUN --base-seed 20263351 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-178_scrun_20263351_4games.json --overwrite
```
