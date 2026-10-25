# EX-199 — SC-RUN results (margin + trial rebalance)

**Prereg:** `EX-199_nwl23_trial_rebalance_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-199_scrun_20263601_5games.json`  
**Git:** `4818b79`  
**Wall:** ~24.3 min (`1460.1` s)

## Mean spread (95% CI)

**−59.6** (**−114.1** to **−5.1**)

| W-D-L | Panel read |
| --- | --- |
| 1–0–4 | **loss-leaning** (CI entirely below zero) |

Per-game spreads: `−146`, `−99`, `+3`, `−44`, `−12`.

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** | **FAIL** (mean **−59.6**) |
| vs **EX-198** (−81.0) | Marginal improvement; still far below **EX-196** (+115.6) |

**10g confirm:** **not run**.

## Mechanism

| Metric | EX-199 | EX-198 |
| --- | ---: | ---: |
| `depth2_cap_hit_fraction` | **0.881** | **0.915** |
| `mean_search_ms_per_decision` | **3775** | **5881** |
| `depth2_trials_full_total` | **2820** | **1584** |

Trial rebalance shifts work toward top equity candidates (more full trials, lower mean ms/dec); strength still **falsified** vs simming on 5g.
