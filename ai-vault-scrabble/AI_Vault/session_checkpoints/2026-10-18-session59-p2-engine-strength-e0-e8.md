# Session 59 — P2-ENGINE-STRENGTH E-0–E-8

**Date:** 2026-10-18  
**git:** `8c0b02e` (dirty)

## Done

- **E-0:** pytest **313 passed**, 1 skipped  
- **E-1:** EX-070 P0 remeasure — mean spread **+4.0**, wall **162.8 s**  
- **E-2–E-4:** seeds, EX-071 prereg, SC-RUN **PASS** (792.5 s conservative)  
- **E-5–E-7:** prefix paired Δ **−37.7** → **NO_ADOPT** (**D-P2-EX071**); no main  
- **E-8:** Macondo level5 stress **ambiguous** (mean **−2.1**)  
- Added `scripts/ex071_trials8.py`, `tests/test_ex071_trials8.py`  

## Artifacts

- `EX-070_p0_rust_remeasure_20261601_40games.json`  
- `EX-071_trials8_probe_20262131_4games.json`  
- `EX-071_trials8_prefix_20262131_10games.json`  
- `bench-external/EX-070_macondo-level5-stress_20262181_10games.json`  

## Gates

`LOOP|iteration=final|gate=PASS|open_tasks=0|initiative=P2-ENGINE-STRENGTH`

### Plain language summary

Champion depth-1 still beats the internal heuristic by about **+4** on the standard 40-game panel. Doubling rollout trials (4→8) did **not** pass adoption gates: it looked worse on a new held-out block vs the heuristic, so defaults stay at 4 trials. A quick Macondo level-5 check with champion settings was inconclusive (wide CI).

### What you should do next

1. If pursuing promotion, preregister **EX-072** (depth-2 single knob, seeds `20262171+`) per plan Lane 2.  
2. Vendor Macondo `leaves.klv2` for simming / S4-TOP (**D-S4-SIMMING-DATA**).  
3. Commit dirty tree when ready.
