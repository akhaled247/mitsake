# EX-167 — union court + **candidates=12** vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V5)

## Rationale

Widen root candidate set before depth-2 eval (beam search / action pruning in large move spaces).

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-167 |
| --- | --- | --- |
| `search_candidates` | 8 | **12** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN: `20263251` … `20263254`; prefix: `20263251` … `20263260`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-167-SCRUN --base-seed 20263251 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-167_scrun_20263251_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-167 --base-seed 20263251 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-167_nwl23_simming_union_cand12_20263251_10games.json --overwrite
```
