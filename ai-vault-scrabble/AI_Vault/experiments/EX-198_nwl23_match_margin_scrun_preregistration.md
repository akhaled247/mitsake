# EX-198 — EX-182 rust + `search_match_margin_weight` vs `macondo-simming`

**Preregistered:** 2026-10-24 (M-164; **S-TIER-B-SEARCH**)

## Hypothesis

Adding **match-margin bias** to depth-2 trial values (`weight × spread`) aligns rollouts with match outcome without Python-only stochastic reply (M-157 **NO-GO** on full `level5_mix` port).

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
| **`search_match_margin_weight`** | **0.05** (single knob) |
| Engine | **`SCRABBLE_ENGINE=rust`** |

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263591` … `20263595` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263591` … `20263600` |

Registered in `docs/plan/benchmark-seeds.md`.

## STOP rules

- SC-RUN: if mean spread ≤ **−40**, **no** 10g confirm.
- No champion promotion; not ladder clear on SC-RUN alone.

## Environment

```text
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

## Command (SC-RUN)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-198 ^
  --base-seed 20263591 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-match-margin-weight 0.05 ^
  --json-out AI_Vault/experiments/bench-external/EX-198_scrun_20263591_5games.json ^
  --overwrite
```
