# EX-194 — EX-185 court @ 2000 ms cap (owner diagnostic 4g)

**Preregistered:** 2026-10-24 (owner in-thread)

## Hypothesis

**EX-185** SC-RUN used depth-2 + `level5_mix` @ **1200 ms** with **100%** depth-2 cap hits and 4g **`significant_win`** (+56.8). Raising only `search_rollout_depth_ms_cap` to **2000 ms** may reduce cap-bound depth-1 fallback and change spread vs the frozen EX-185 court.

## Court

Frozen **EX-185** except ms cap:

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | **2**, ms cap **2000**, k **12**, trials **8**, `equity_score_union` |
| `search_reply_eval` | **`level5_mix`** |
| Engine | `SCRABBLE_ENGINE=rust` (depth-2 rollouts **Python** when `reply_eval≠max_score`) |

**Single knob vs EX-185:** `search_rollout_depth_ms_cap` **1200 → 2000**.

## Seeds

Owner diagnostic 4g: `20263551` … `20263554` (fresh block after M-128).

## STOP

Mean spread ≤ **−40** → log only; no adoption claims.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-194-SCRUN --base-seed 20263551 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 2000 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-194_scrun_20263551_4games.json --overwrite
```

## Gates

`classify_prefix_panel` on 4g; report **mean spread (95% CI)**. **Not** ladder clear — compare descriptively to EX-185 @ 1200 ms.
