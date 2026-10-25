# EX-197 — SC-RUN results (rust + M-99 `depth2_equity_gap_max=8.0`)

**Prereg:** `EX-197_nwl23_m99_gap8_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-197_scrun_20263581_5games.json`  
**Git:** `4818b79`  
**Wall:** ~17.3 min (`1039.5` s)

## Mean spread (95% CI)

**+10.4** (**−62.8** to **+83.6**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 2–0–3 | **ambiguous** |

Per-game spreads (search): `−62`, `−15`, `+86`, `−68`, `+111` (seeds `20263581`–`20263585`).

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** → no 10g | **PASS** (mean **+10.4** > −40) |
| 5g `significant_win` | **No** — ambiguous; CI crosses zero |

**10g confirm:** **not run** (ambiguous 5g; owner gate same as **EX-196** / **M-127** pattern).

## Mechanism notes (rust court)

| Field | EX-197 (gap **8.0**) | EX-191 (gap **10.0**) | EX-196 (no gap) |
| --- | ---: | ---: | ---: |
| `depth2_cap_hit_fraction` | **0.794** (54/68) | **0.70** (35/50) | **0.966** (56/58) |
| `mean_search_ms_per_decision` | **4499** | **3764** | **10548** |

Tighter gap **8.0** reduced cap-hit vs post–slice C baseline (**EX-196**) but did **not** lift 5g mean above **EX-196** SC-RUN (**+115.6**); variance dominates.

## Baselines (read-only)

| EX | Knob | SC-RUN mean (95% CI) |
| --- | --- | --- |
| EX-196 | null | **+115.6** (−21.7 to +252.9) |
| EX-191 | gap 10.0 | **+21.8** (−98.9 to +142.4) |
| **EX-197** | gap **8.0** | **+10.4** (−62.8 to +83.6) |
