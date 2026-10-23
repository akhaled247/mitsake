# EX-188 — SC-RUN results (`depth2_equity_gap_max=10.0`)

**Prereg:** `EX-188_depth2_equity_gap_preregistration.md`  
**Artifact:** `bench-external/EX-188_scrun_20263481_4games.json`  
**Wall:** ~18.7 min (`1119.1` s)

## Mean spread (95% CI)

**+84.3** (**−46.5** to **+215.0**)

| W-D-L | Gate |
| --- | --- |
| 2–0–2 | **ambiguous** (`classify_prefix_panel`) |

## Mechanism notes

- **Python** search path (rust disabled when `depth2_equity_gap_max` is set).
- `search_diagnostics`: **75.6%** depth-2 cap-hit fraction; high per-decision ms (**~2902** mean).
- One game wall **~811 s** (seed `20263482`) — variance dominates 4g read.

## STOP / follow-up

Mean **> −40** but CI crosses zero — **no** 10g without new prereg. Not a rust court candidate until gap gate can run without disabling rust (engineering follow-up).
