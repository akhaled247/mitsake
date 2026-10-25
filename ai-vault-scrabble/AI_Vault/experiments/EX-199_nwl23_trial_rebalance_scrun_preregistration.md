# EX-199 — EX-182 + match margin + trial rebalance vs `macondo-simming`

**Preregistered:** 2026-10-24 (M-166; **S-TIER-B-SEARCH**)

## Hypothesis

**Clock-smart effort:** reallocate depth-2 trials among top-4 equity candidates (inverse gap weights) under fixed ms cap improves decisions on M-146 inflection plies without ms-cap widen.

## Court

**EX-198 engineering package** + one additional knob:

| Parameter | Value |
| --- | --- |
| (EX-198 package) | `search_match_margin_weight` **0.05** |
| **`search_depth2_trial_rebalance_top_k`** | **4** (single new knob) |
| Engine | **`SCRABBLE_ENGINE=rust`** |

All other kwargs match **EX-182** / **EX-198**.

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263601` … `20263605` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263601` … `20263610` |

## STOP rules

Same as **EX-198**. Skip if **EX-198** engineering not shipped (fallback: EX-182 + rebalance knob only — not used here).

## Command (SC-RUN)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-199 ^
  --base-seed 20263601 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-match-margin-weight 0.05 ^
  --search-depth2-trial-rebalance-top-k 4 ^
  --json-out AI_Vault/experiments/bench-external/EX-199_scrun_20263601_5games.json ^
  --overwrite
```
