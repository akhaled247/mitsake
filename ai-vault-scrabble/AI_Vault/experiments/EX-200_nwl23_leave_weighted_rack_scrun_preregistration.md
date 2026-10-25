# EX-200 — EX-182 + leave-weighted rack sampling vs `macondo-simming`

**Preregistered:** 2026-10-24 (M-181; **S-TIER-B-POMDP-CORE**)

## Hypothesis

**Leave-weighted opponent rack draws** (`search_leave_weighted_rack_sample`) improve depth-2 trial realism vs uniform bag sampling without rust `level5_mix` (M-173 **NO-GO**).

## Court

Frozen **EX-182** except one knob:

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| `search_rollout_depth` | **2** |
| `search_rollout_depth_ms_cap` | **1200** |
| `search_candidates` | **12** |
| `search_trials` | **8** |
| `search_candidate_pool` | `equity_score_union` |
| `search_reply_eval` | `max_score` |
| `search_rollout_utility` | `legacy` |
| **`search_leave_weighted_rack_sample`** | **0.25** |
| `search_match_margin_weight` | **off** |
| Engine | **`SCRABBLE_ENGINE=rust`** |

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263621` … `20263625` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263621` … `20263630` |

## STOP rules

- SC-RUN mean ≤ **−40** → no 10g confirm.
- No champion promotion.

## Command (SC-RUN)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-200 ^
  --base-seed 20263621 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-leave-weighted-rack-sample 0.25 ^
  --json-out AI_Vault/experiments/bench-external/EX-200_scrun_20263621_5games.json ^
  --overwrite
```
