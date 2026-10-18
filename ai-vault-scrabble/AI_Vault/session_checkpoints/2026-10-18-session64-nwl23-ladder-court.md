# Session 64 — NWL23 ladder strength court (EX-100)

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Completed

- Registered seeds **EX-100** `20262421`–`20262430` in `benchmark-seeds.md`
- **EX-100** prereg + run: Track B **trials=8** vs formal `macondo-hasty-cgp` → **crushed** (−50.3, 3–7); wall 38 s; `s4_macondo_climb.py` exit 0
- Vault: `S4_ladder_state.md`, cross-discipline notes, `tasks/plan.md`, ladder todo archive

## Ladder disposition

- **Formal rung 1:** still **BLOCKED** on `macondo-hasty-cgp` (worse than EX-099)
- **trials=8:** rejected for this rung (EX-100 evidence)
- EX-096 level5 formal re-probe **not started** (gated on rung 1)
- N-7 (EX-106+) **not started**

## Artifacts

- `bench-external/EX-100_nwl23_hasty_cgp_trials8_20262421_10games.json`
- `EX-100_nwl23_hasty_cgp_trials8_preregistration.md`, `EX-100_nwl23_hasty_cgp_trials8_results.md`

## Code / tests

- No engine or harness code changes this session → pytest not re-run (prior session: 327 passed)

```text
LOOP|iteration=1|gate=na|open_tasks=6|initiative=NWL23-MACONDO-ELITE|blocked_at=hasty-cgp|ex=100
DONE|session64|ex=100;gate=crushed;mean=-50.3;blocked=hasty-cgp;next=prereg_new_knob_or_policy_audit
```
