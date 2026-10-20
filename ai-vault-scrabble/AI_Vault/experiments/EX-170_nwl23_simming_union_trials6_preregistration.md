# EX-170 — union court + **trials=6** vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V8)

## Rationale

Intermediate MC budget between EX-162 (4) and EX-166 (8); diminishing returns curve probe.

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-170 |
| --- | --- | --- |
| `search_trials` | 4 | **6** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN: `20263281` … `20263284`; prefix: `20263281` … `20263290`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-170-SCRUN --base-seed 20263281 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 6 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-170_scrun_20263281_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-170 --base-seed 20263281 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 6 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-170_nwl23_simming_union_trials6_20263281_10games.json --overwrite
```
