# EX-194 — SC-RUN results (EX-185 court @ 2000 ms)

**Prereg:** `EX-194_ex185_ms2000_owner_diagnostic_preregistration.md`  
**Artifact:** `bench-external/EX-194_scrun_20263551_4games.json`  
**Wall:** ~20.6 min (`1238.4` s)

## Mean spread (95% CI)

**+22.3** (**−35.8** to **+80.3**)

| W-D-L | Gate |
| --- | --- |
| 2–0–2 | **ambiguous** per `classify_prefix_panel` |

Per-game spreads: **+40**, **−37**, **+97**, **−11** (seeds `20263551`–`20263554`).

## vs EX-185 @ 1200 ms (same court except ms cap)

| Panel | ms cap | Mean (95% CI) | Gate | `depth2_cap_hit_fraction` |
| --- | --- | --- | --- | --- |
| **EX-185** | 1200 | **+56.8** (+23.8 to +89.7) | significant_win (4g) | **1.0** |
| **EX-194** | 2000 | **+22.3** (−35.8 to +80.3) | ambiguous | **0.979** |

2000 ms did **not** eliminate cap hits on this panel; fallback depth-1 trial mass remains dominant (`depth2_trials_fallback_depth1_total` **6051** vs **285** full trials).

## Notes

- **Python** depth-2 + `level5_mix` (same backend as EX-185).
- **Not** ladder clear; owner diagnostic only — no champion or court adoption.
