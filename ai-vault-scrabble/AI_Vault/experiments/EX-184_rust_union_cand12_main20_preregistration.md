# EX-184 — 20g main (frozen EX-182 court) vs `macondo-simming`

**Preregistered:** 2026-10-21 (session A / M-90; **no new knob** — statistics on EX-182 court)

## Hypothesis

10g confirm **+15.3** (95% CI **−58.7** to **+89.3**) is underpowered; **20g** on fresh seeds may support **`significant_win`** for rung 13 disposition (M-84).

## Court

Frozen **EX-182**:

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | 2, ms cap **1200**, k **12**, trials **8**, `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` |

## Seeds

Main 20: `20263421` … `20263440` (no SC-RUN stop — preregistered main only).

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-184-MAIN --base-seed 20263421 --games 20 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-184_nwl23_rust_union_cand12_main_20263421_20games.json --overwrite
```

## Gates

`classify_prefix_panel` on 20g; report **mean spread (95% CI)**. **M-84** only if **`significant_win`**.
