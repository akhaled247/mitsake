# EX-168 — union court + **ms cap 1500** vs `macondo-simming` (SC-RUN probe)

**Preregistered:** 2026-10-19 (session 74, long-8h V6)

## Rationale

Session 73: ms alone failed on equity pool; cheap SC-RUN probe on union baseline (faster anytime cap).

## Court (single knob vs EX-162)

| Parameter | EX-162 | EX-168 |
| --- | --- | --- |
| `search_rollout_depth_ms_cap` | 1200 | **1500** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN only: `20263261` … `20263264`. **No formal 10g** per long-session plan.

## STOP

Document mean spread (95% CI); crushed if mean ≤ **−40**.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-168-SCRUN --base-seed 20263261 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1500 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-168_scrun_20263261_4games.json --overwrite
```
