# EX-203 — SC-RUN results (leave-weighted rack 0.35)

**Prereg:** `EX-203_nwl23_leave_weighted_rack_v2_scrun_preregistration.md`  
**Fit:** `M-201_offline_reply_fit_v2_memo.md`  
**Artifact:** `bench-external/EX-203_scrun_20263661_5games.json`  
**Wall:** ~14.5 min (`867.4` s)

## Mean spread (95% CI)

**−11.8** (**−117.8** to **+94.2**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 2–0–3 | **ambiguous** |

Per-game spreads: `+156`, `+40`, `−166`, `−15`, `−74`.

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** | **PASS** (mean **−11.8**) |
| vs **EX-200** 5g (−5.0) | Not clearly better on 5g |
| **10g confirm** | **Not run** (ambiguous; owner discretion) |

## Mechanism

| Metric | EX-203 |
| --- | ---: |
| `search_leave_weighted_rack_sample` | **0.35** |
| `depth2_cap_hit_fraction` | **0.612** |
| `mean_search_ms_per_decision` | **5017** |

**EX-204:** not preregistered (M-193 reply **HALT**).
