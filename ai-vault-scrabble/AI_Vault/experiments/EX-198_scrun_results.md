# EX-198 — SC-RUN results (rust + `search_match_margin_weight=0.05`)

**Prereg:** `EX-198_nwl23_match_margin_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-198_scrun_20263591_5games.json`  
**Git:** `4818b79`  
**Wall:** ~12.9 min (`772.1` s)

## Mean spread (95% CI)

**−81.0** (**−173.2** to **+11.2**)

| W-D-L | Panel read |
| --- | --- |
| 0–0–5 | **ambiguous** (CI crosses zero; all losses) |

Per-game spreads: `−13`, `−265`, `−67`, `−16`, `−44` (seeds `20263591`–`20263595`).

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** → no 10g | **FAIL** (mean **−81.0**) |
| vs **EX-196** baseline (+115.6 SC-RUN) | **Falsified** on 5g |

**10g confirm:** **not run**.

## Mechanism (rust)

| Metric | EX-198 | EX-196 (ref) |
| --- | ---: | ---: |
| `depth2_cap_hit_fraction` | **0.915** (54/59) | **0.966** |
| `mean_search_ms_per_decision` | **5881** | **10548** |

Knob visible in JSON (`search_match_margin_weight=0.05`); strength signal **negative** vs EX-182 baseline on this panel.
