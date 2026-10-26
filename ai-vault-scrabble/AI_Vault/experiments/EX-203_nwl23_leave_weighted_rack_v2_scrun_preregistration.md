# EX-203 — EX-182 + leave-weight **0.35** vs `macondo-simming`

**Preregistered:** 2026-10-25 (M-202; **S-RUNG13-SIMMING-CLOSE**)  
**Fit:** [`M-201_offline_reply_fit_v2_memo.md`](M-201_offline_reply_fit_v2_memo.md)

## Hypothesis

Higher leave-weighted rack sampling (**0.35**) improves depth-2 trial realism vs v2b `macondo_reply` labels on held-out seeds (no peek at this block during fit).

## Court

Frozen **EX-182** except:

| Parameter | Value |
| --- | --- |
| **`search_leave_weighted_rack_sample`** | **0.35** |
| All other kwargs | EX-182 defaults (rust depth-2 @ 1200 ms) |

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263661` … `20263665` |
| Confirm 10g (if mean **> −40**) | `20263661` … `20263670` |

## STOP rules

- No champion promotion.
- One knob only.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-203 ^
  --base-seed 20263661 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-leave-weighted-rack-sample 0.35 ^
  --json-out AI_Vault/experiments/bench-external/EX-203_scrun_20263661_5games.json ^
  --overwrite
```
