# EX-197 — EX-182 rust + M-99 fit `depth2_equity_gap_max=8.0` vs `macondo-simming`

**Preregistered:** 2026-10-24 (M-141; **S-RUNG13-SERIAL-B**)

## Hypothesis

**M-140** exploratory fit on EX-184 loss harvest (**100%** depth-2 cap-hit) proposes a **tighter** equity-gap gate than **EX-191** (`10.0`). **EX-197** falsifies whether **`8.0`** improves simming spread on held-out seeds without leaving the rust EX-182 court.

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
| **`search_depth2_equity_gap_max`** | **8.0** (single knob from **M-140**) |
| Engine | **`SCRABBLE_ENGINE=rust`** |

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263581` … `20263585` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263581` … `20263590` |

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
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-197-SCRUN ^
  --base-seed 20263581 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-depth2-equity-gap-max 8.0 ^
  --json-out AI_Vault/experiments/bench-external/EX-197_scrun_20263581_5games.json ^
  --overwrite
```

## Baselines (read-only)

| EX | `depth2_equity_gap_max` | SC-RUN mean (95% CI) |
| --- | ---: | --- |
| EX-196 | null | **+115.6** (−21.7 to +252.9), 5g ambiguous |
| EX-191 | 10.0 | **+21.8** (−98.9 to +142.4), 4g ambiguous |

## Out of scope

- ms-cap, trials, `level5_mix`, champion default changes.
