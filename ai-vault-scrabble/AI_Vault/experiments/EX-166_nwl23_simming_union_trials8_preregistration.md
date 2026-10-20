# EX-166 — union court + **trials=8** vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V4)

## Rationale

EX-160 crushed with equity pool + trials 8; union pool may reduce variance enough for extra rollouts to help (Monte Carlo sample complexity).

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-166 |
| --- | --- | --- |
| `search_trials` | 4 | **8** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN: `20263241` … `20263244`; prefix: `20263241` … `20263250`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-166-SCRUN --base-seed 20263241 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-166_scrun_20263241_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-166 --base-seed 20263241 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-166_nwl23_simming_union_trials8_20263241_10games.json --overwrite
```
