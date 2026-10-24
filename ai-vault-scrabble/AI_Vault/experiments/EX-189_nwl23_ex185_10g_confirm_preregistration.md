# EX-189 — EX-185 court 10g confirm vs `macondo-simming` (owner-gated)

**Preregistered:** 2026-10-22 (session N / M-103)  
**Status:** **complete** — `EX-189_10g_confirm_results.md` + bench JSON (owner approved 2026-10-22).

## Why this exists

**EX-185** SC-RUN (4g) reported mean spread **+56.8** (95% CI **+23.8** to **+89.7**) with gate label **`significant_win`** on the 4g prefix only. That is **not** ladder clear (prereg SC-RUN-only; high cap-hit mass). **M-100** lists **EX-189** as the sole owner-gated follow-up to confirm or falsify the EX-185 court on fresh seeds.

## Hypothesis

Frozen **EX-185** kwargs reproduce positive spread on **n=10** independent games without crossing the preregistered STOP line.

## Court (frozen EX-185)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | **2**, ms cap **1200**, k **12**, trials **8**, `equity_score_union` |
| `search_reply_eval` | **`level5_mix`** (single knob vs EX-182) |
| Knob count | **one** (`search_reply_eval` package at depth-2; all other search kwargs match EX-182) |

## Engine path and cap-hit risk (from EX-185)

| Topic | Detail |
| --- | --- |
| **Rust vs Python** | `level5_mix` reply at depth-2 makes rollouts **ineligible for rust** (`SearchAgent._rust_rollout_eligible`); the match uses **Python** depth-2 for search turns. This is **not** the rust union court validated on **EX-184** main. |
| **Cap hits** | EX-185 SC-RUN: **`depth2_cap_hit_fraction=1.0`** every game — ms cap binds; most trial mass falls back to depth-1 with mixed reply. A 10g confirm may be **latency-heavy** (~5+ min/game observed class) and **policy-mixed** (cap-bound depth-1 + level5_mix ply-1). |
| **Compare** | EX-182 SC-RUN **+61.3** on `20263411+` used rust **max_score** reply with partial cap hits — different effort allocation than EX-185. |

## Seeds

10g confirm (reserved, **do not run until owner OK**): `20263491` … `20263500` (`benchmark-seeds.md`).

## STOP

Preregistered panel STOP: mean spread ≤ **−40** → halt confirm early; log results; no further expansion without new `EX-###`.

## Gates (if owner approves run)

- Report **mean spread (95% CI)** from artifact `spread_ci95`.
- Ladder **`significant_win`** on 10g requires CI lower **> 0** per `classify_prefix_panel` / S4 rules — 4g **`significant_win`** does **not** transfer.
- **Does not** clear rung 13 without owner disposition (**M-84**); **M-100** keeps rung 13 **BLOCKED**.

## Command (owner approval required — do not execute in autonomous closeout)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-189 --base-seed 20263491 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-189_nwl23_ex185_10g_20263491_10games.json --overwrite
```

## Owner gate (M-103)

- [x] Owner reads cap-hit + Python-path notes above and approves 10g wall budget.
- [x] `EX-189_10g_confirm_results.md` + `bench-external/EX-189_nwl23_ex185_10g_20263491_10games.json`
