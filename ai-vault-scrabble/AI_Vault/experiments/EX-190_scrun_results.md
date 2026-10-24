# EX-190 — SC-RUN results (`trials=10` vs `macondo-hasty-cgp`)

**Prereg:** `EX-190_nwl23_hasty_cgp_trials10_preregistration.md`  
**Artifact:** `bench-external/EX-190_scrun_20263501_4games.json`  
**Git:** `4a22c28`  
**Wall:** **57.0 s** total (~9–19 s/game)

## Mean spread (95% CI)

**−18.0** (**−93.5** to **+57.5**)

| W-D-L | Gate |
| --- | --- |
| 1–0–3 | **ambiguous** (`classify_prefix_panel`) |

Per-game spreads: −34, +94, −52, −80 (seeds `20263501`–`20263504`).

## STOP / M-116

SC-RUN mean **−18.0** **> −40** → **10g confirm eligible** on **M-116** (same opponent/kwargs); not run this session.

## Search diagnostics (panel aggregate)

| Field | Value |
| --- | --- |
| `depth2_cap_hit_fraction` | **0.457** |
| `mean_search_ms_per_decision` | **1155.5** |
| `search_rollout_elapsed_ms_total` | 53155 |

Rust depth-2 path; `trials=10` vs EX-182-class `trials=8`.

## EX-190-D simming diagnostic (optional M-115)

**Prereg:** `EX-190-D_nwl23_simming_diagnostic_preregistration.md`  
**Artifact:** `bench-external/EX-190-D_scrun_20263511_4games.json`  
**Wall:** **588.3 s** (~10 min)

**Mean spread (95% CI):** **−140.5** (**−301.9** to **+20.9**) — **diagnostic only**; 1–0–3, **`crushed`** (`classify_prefix_panel`).

## Disposition

**No adoption.** `trials=10` does not clear promotion SC-RUN on 4g; confirm may still be run per prereg STOP rule (mean > −40) on **M-116** if owner wants variance reduction — CI is wide.
