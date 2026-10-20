# EX-165 — union court + **ms cap 1800** vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V3)

## Rationale

EX-159 (equity pool) crushed at ms 1800; EX-162 union escaped crushed. Retest ms knob on **union** baseline (anytime search bias–variance).

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-165 |
| --- | --- | --- |
| `search_rollout_depth_ms_cap` | 1200 | **1800** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN: `20263231` … `20263234`; prefix: `20263231` … `20263240`.

## STOP

SC-RUN mean ≤ **−40** → no prefix.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-165-SCRUN --base-seed 20263231 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-165_scrun_20263231_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-165 --base-seed 20263231 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-165_nwl23_simming_union_ms1800_20263231_10games.json --overwrite
```
