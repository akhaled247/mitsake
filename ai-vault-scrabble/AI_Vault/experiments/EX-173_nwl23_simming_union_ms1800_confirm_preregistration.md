# EX-173 — backup confirm **EX-165** court (union + **ms 1800**) vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 75, contingency)

## Rationale

If **EX-171** SC-RUN **crushed** or lead confirm fails clear bar, confirm **EX-165** court on fresh seeds (second-best long-8 ambiguous prefix **−35.8**).

## Court (frozen = EX-165)

| Parameter | EX-162 | EX-173 |
| --- | --- | --- |
| `search_rollout_depth_ms_cap` | 1200 | **1800** |
| Other | EX-162 union court | unchanged |

## Seeds

SC-RUN: `20263331` … `20263334`; confirm prefix: `20263331` … `20263340`.

## STOP

SC-RUN mean ≤ **−40** → no 10g.

## Gates

`classify_prefix_panel` on 10g; report **mean spread (95% CI)**.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='900'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-173-SCRUN --base-seed 20263331 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-173_scrun_20263331_4games.json --overwrite

.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-173 --base-seed 20263331 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-173_nwl23_simming_union_ms1800_confirm_20263331_10games.json --overwrite
```
