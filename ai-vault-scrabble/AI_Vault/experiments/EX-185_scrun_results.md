# EX-185 — SC-RUN results (depth-2 + `level5_mix` reply)

**Prereg:** `EX-185_nwl23_simming_level5_mix_depth2_preregistration.md`  
**Artifact:** `bench-external/EX-185_scrun_20263451_4games.json`  
**Wall:** ~21 min (`1261.6` s)

## Mean spread (95% CI)

**+56.8** (**+23.8** to **+89.7**)

| W-D-L | Gate |
| --- | --- |
| 4–0–0 | **`significant_win`** per `classify_prefix_panel` (4g only; **not** ladder clear — prereg SC-RUN-only) |

## Mechanism notes

- Rollouts used **Python** depth-2 (`level5_mix` disables rust search path).
- `search_diagnostics`: **100%** depth-2 cap hits per game (`depth2_cap_hit_fraction=1.0`); most trial mass on depth-1 fallback with mixed reply.
- Compare EX-182 SC-RUN **+61.3** on `20263411+` (rust max_score reply, partial cap hits).

## STOP

Mean **> −40** — would allow a follow-up 10g only under a **new** prereg; this EX is SC-RUN-only per M-93.
