# EX-163 — rung 13 **confirm** EX-162 union court vs `macondo-simming`

**Preregistered:** 2026-10-19 (session 74, long-8h V1)

## Rationale

EX-162 prefix **−37.1** (95% CI **−96.3** to **+22.1**), gate **ambiguous**. Fresh-seed confirm (EX-152 pattern after EX-151) before adopting simming court for rungs 14–18.

## Court (frozen EX-162)

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 8 |
| `search_trials` | 4 |
| `search_equity_lead_floor` | omitted |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| `search_candidate_pool` | **`equity_score_union`** |
| Backend | `SCRABBLE_ENGINE=rust` |
| Opponent | `macondo-simming` |

## Seeds

SC-RUN: `20263211` … `20263214` (4g); prefix: `20263211` … `20263220` (10g).

## STOP

SC-RUN mean spread ≤ **−40** → no 10g prefix.

## Gates

`classify_prefix_panel` on 10g; report **mean spread (95% CI)**.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-163-SCRUN --base-seed 20263211 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-163_scrun_20263211_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-163 --base-seed 20263211 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-163_nwl23_simming_confirm_20263211_10games.json --overwrite
```
