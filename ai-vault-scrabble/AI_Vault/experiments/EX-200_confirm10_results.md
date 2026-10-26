# EX-200 — 10g confirm results (leave-weighted rack 0.25)

**Prereg:** `EX-200_nwl23_leave_weighted_rack_confirm10_preregistration.md`  
**Artifact:** `bench-external/EX-200_confirm10_20263621_10games.json`  
**Git:** `17f058f`  
**Experiment id in JSON:** `EX-200-confirm10`  
**Wall:** ~33.9 min (`2032.1` s)

## Mean spread (95% CI)

**−43.2** (**−109.4** to **+23.0**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 3–1–6 | **crushed** (mean ≤ **−40**) |

Per-game spreads: `+47`, `−86`, `+123`, `−181`, `−100`, `0`, `−94`, `−37`, `−190`, `+86`.

## Relation to 5g SC-RUN

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| SC-RUN 5g | **−5.0** (−70.5 to +60.5) | ambiguous |
| **Confirm 10g** | **−43.2** (−109.4 to +23.0) | **crushed** |

10g mean **regressed** vs optimistic 5g; **no** `significant_win`. Rung 13 remains **BLOCKED**.

## STOP rules

| Rule | Outcome |
| --- | --- |
| SC-RUN mean > **−40** → 10g allowed | **PASS** (ran per M-196) |
| Confirm `significant_win` | **No** |
| Confirm crushed (mean ≤ **−40**) | **Yes** — court not promoted |

## Mechanism

| Metric | EX-200 confirm 10g |
| --- | ---: |
| `depth2_cap_hit_fraction` | **0.795** |
| `mean_search_ms_per_decision` | **6843** |
