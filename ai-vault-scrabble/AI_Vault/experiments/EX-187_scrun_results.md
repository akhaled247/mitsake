# EX-187 — SC-RUN results (diagnostic vs `macondo-simming-infer`)

**Prereg:** `EX-187_macondo_simming_infer_diagnostic_preregistration.md`  
**Artifact:** `bench-external/EX-187_scrun_20263471_4games.json`  
**Wall:** ~12.7 min (`761.3` s)

## Mean spread (95% CI)

**−34.3** (**−94.7** to **+26.2**)

| W-D-L | Gate |
| --- | --- |
| 1–0–3 | **ambiguous** (`classify_prefix_panel`) — **diagnostic only** (not rung 13 / infer ladder) |

## Notes

- Mean **> −40** (STOP not triggered) but negative point estimate vs belief-state opponent.
- `search_diagnostics`: **54.5%** depth-2 cap-hit fraction (24/44 decisions); compare EX-184 main **0%** cap hits vs rack `macondo-simming`.
- Opponent: `SIMMING_INFER_BOT` on frozen **EX-182** court (rust, k=12, trials=8, ms=1200, union).
