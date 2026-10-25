# EX-201 — SC-RUN results (PV candidate-first)

**Prereg:** `EX-201_nwl23_pv_candidate_first_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-201_scrun_20263631_5games.json`  
**Wall:** ~37.1 min (`2224.2` s)

## Mean spread (95% CI)

**−33.2** (**−122.9** to **+56.5**)

| W-D-L | Panel read |
| --- | --- |
| 2–0–3 | **ambiguous** (CI crosses zero) |

Per-game spreads: `−107`, `+107`, `−55`, `−143`, `+32`.

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** | **PASS** (mean **−33.2**) |
| vs **EX-200** (−5.0) | Worse on 5g; PV reorder not adopted |

**10g confirm:** eligible; **not run**.

## Mechanism

| Metric | EX-201 | EX-200 |
| --- | ---: | ---: |
| `depth2_cap_hit_fraction` | **0.915** | **0.915** |
| `mean_search_ms_per_decision` | **22118** | **38461** |
| `depth2_trials_full_total` | **1498** | **1301** |
