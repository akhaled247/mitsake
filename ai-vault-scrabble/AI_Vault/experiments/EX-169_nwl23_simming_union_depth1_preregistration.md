# EX-169 — **depth-1 union** baseline vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V7)

## Rationale

Ablate depth-2: is second ply worth nested-MC opponent cost? (MDP depth vs opponent rollouts.)

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-169 |
| --- | --- | --- |
| `search_rollout_depth` | 2 | **1** |
| `search_candidate_pool` | `equity_score_union` | `equity_score_union` |
| Other | k=8, trials=4, max_score/legacy | unchanged |

## Seeds

SC-RUN: `20263271` … `20263274`; prefix: `20263271` … `20263280`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-169-SCRUN --base-seed 20263271 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 1 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-169_scrun_20263271_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-169 --base-seed 20263271 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 1 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-169_nwl23_simming_union_depth1_20263271_10games.json --overwrite
```
