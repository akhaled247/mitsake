# Session 63 — NWL23 ladder strength court (EX-097–098)

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Completed

- **EX-097:** HASTY re-probe `20262391+` → **ambiguous** (+25.9, 5–5); wall 86 s  
- **EX-098:** Track B depth-2 @ 1200 ms vs HASTY → **crushed** (−47.0); wall 100 s  
- Harness fix: `merge_external_scores` records search kwargs (test `test_merge_external_records_search_kwargs`)  
- **pytest:** 327 passed, 1 skipped  

## Ladder disposition

- **Formal S4 head:** still **BLOCKED** at `macondo-hasty` (no significant_win)  
- EX-096 level5 formal re-probe **not started** (gated on rung 1)  
- N-7 (EX-106+) **not started**  

## Owner draft

- **DEC-NWL23-HASTY-ORACLE (pending):** lua `gen#1` vs CGP `BestPlay(HASTY)` as formal rung-1 court — see `STRENGTH_CROSS_DISCIPLINE_NOTES.md` § NWL23 HASTY  

## Artifacts

- `bench-external/EX-097_nwl23_hasty_20262391_10games.json`  
- `bench-external/EX-098_nwl23_hasty_depth2_20262401_10games.json`  
- `EX-097_nwl23_hasty_reprobe_results.md`, `EX-098_nwl23_hasty_depth2_improve_results.md`  

```text
LOOP|iteration=1|gate=PASS|open_tasks=6|initiative=NWL23-MACONDO-ELITE|blocked_at=hasty
DONE|session63|halt_budget|ex=097-098;pytest=327,1skip;blocked=hasty;next=owner_DEC+optional_depth1_reprobe
```
