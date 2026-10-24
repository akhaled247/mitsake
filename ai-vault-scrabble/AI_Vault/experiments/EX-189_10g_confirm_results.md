# EX-189 — 10g confirm results (frozen EX-185 court)

**Prereg:** `EX-189_nwl23_ex185_10g_confirm_preregistration.md`  
**Artifact:** `bench-external/EX-189_nwl23_ex185_10g_20263491_10games.json`  
**Wall:** ~71 min (`4258.4` s)  
**Owner:** explicit OK 2026-10-22

## Mean spread (95% CI)

**+19.4** (**−34.7** to **+73.5**)

| W-D-L | Gate |
| --- | --- |
| 4–0–6 | **ambiguous** (`classify_prefix_panel`) |

## vs EX-185 SC-RUN (4g)

| Panel | Mean (95% CI) | Gate |
| --- | --- | --- |
| EX-185 4g | **+56.8** (+23.8 to +89.7) | significant_win (4g only) |
| EX-189 10g | **+19.4** (−34.7 to +73.5) | ambiguous |

4g optimism **does not** hold at n=10; CI crosses zero.

## Mechanism notes

- **Python** depth-2 + `level5_mix` (same as EX-185).
- `search_diagnostics`: **95.8%** depth-2 cap-hit fraction; mean **~20.1 s** search ms/decision.
- Game walls **175–1281 s** (game 1 **1281 s** dominated total wall).

## Ladder / STOP

- STOP line (mean ≤ **−40**): **not** triggered.
- **No** `significant_win` on 10g (CI lower **−34.7** ≤ 0) — rung 13 remains **BLOCKED**; **M-84** N/A.
- Court is **not** a rust union adoption candidate; label **EX-185 path** separately from **EX-182** lead court.
