# EX-195 — EX-182 rust court @ 2000 ms cap (owner diagnostic 4g)

**Preregistered:** 2026-10-24 (owner in-thread)

## Hypothesis

**EX-182** rust union depth-2 @ **2000 ms** on full `macondo-simming` 4g should show **lower** panel `depth2_cap_hit_fraction` than EX-185/EX-194 Python `level5_mix` at the same cap, and is comparable to the fixed-trace ms sweep (~4% on opening trace only).

## Court

Frozen **EX-182** except ms cap:

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | **2**, ms cap **2000**, k **12**, trials **8**, `equity_score_union` |
| `search_reply_eval` | **`max_score`** (rust depth-2 eligible) |

**Single knob vs EX-182 @ 1200:** `search_rollout_depth_ms_cap` **1200 → 2000**.

## Seeds

Owner diagnostic 4g: `20263561` … `20263564`.

## STOP

Mean spread ≤ **−40** → log only; no adoption claims.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-195-SCRUN --base-seed 20263561 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 2000 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-195_scrun_20263561_4games.json --overwrite
```
