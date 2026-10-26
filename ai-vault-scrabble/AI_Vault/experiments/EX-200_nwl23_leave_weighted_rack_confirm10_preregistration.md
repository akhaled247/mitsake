# EX-200 — 10g confirm vs `macondo-simming`

**Preregistered:** 2026-10-25 (M-195; **S-RUNG13-SIMMING-CLOSE**)  
**SC-RUN:** [`EX-200_scrun_results.md`](EX-200_scrun_results.md) mean **−5.0** (95% CI **−70.5** to **+60.5**) — confirm **allowed** (mean **> −40**).

## Court

Identical to [`EX-200_nwl23_leave_weighted_rack_scrun_preregistration.md`](EX-200_nwl23_leave_weighted_rack_scrun_preregistration.md) SC-RUN kwargs (`search_leave_weighted_rack_sample=0.25`, EX-182 otherwise).

## Seeds

| Phase | Seeds |
| --- | --- |
| Confirm **10g** | `20263621` … `20263630` |

## STOP rules (M-181)

- No champion promotion.
- Classify via `classify_prefix_panel` in results md.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-200-confirm10 ^
  --base-seed 20263621 ^
  --games 10 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-leave-weighted-rack-sample 0.25 ^
  --json-out AI_Vault/experiments/bench-external/EX-200_confirm10_20263621_10games.json ^
  --overwrite
```
