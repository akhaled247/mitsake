# EX-200 — SC-RUN results (leave-weighted rack sampling)

**Prereg:** `EX-200_nwl23_leave_weighted_rack_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-200_scrun_20263621_5games.json`  
**Wall:** ~72.5 min (`4348.0` s)

## Mean spread (95% CI)

**−5.0** (**−70.5** to **+60.5**)

| W-D-L | Panel read |
| --- | --- |
| 3–0–2 | **ambiguous** (CI crosses zero) |

Per-game spreads: `+45`, `−50`, `+12`, `+77`, `−109`.

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** | **PASS** (mean **−5.0**) |
| vs **EX-198** (−81.0) | Large improvement on 5g |

**10g confirm:** eligible per prereg; **not run** this phase (owner discretion).

## Mechanism

| Metric | EX-200 |
| --- | ---: |
| `depth2_cap_hit_fraction` | **0.915** |
| `mean_search_ms_per_decision` | **38461** |
