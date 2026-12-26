# Todo: S4 ladder climb + Track B improvement loop

**Initiative:** `S4-CLIMB-IMPROVE`  
**Plan:** [`tasks/plan.md`](plan.md)  
**Status:** **COMPLETE** (S4-TOP deferred — **D-S4-SIMMING-DATA**)

**Superseded by:** [`../plan.md`](../plan.md) + [`../todo.md`](../todo.md) (`NWL23-MACONDO-ELITE`).

```text
LOOP|initiative=S4-CLIMB-IMPROVE|open_tasks=0|phase=done|constraints=CONSTRAINTS.md|s4_top=BLOCKED
```

## Phase 0 — Bootstrap

- [x] **P-0:** Register EX-052 seeds `20261951`–`20261960` in `docs/plan/benchmark-seeds.md`  
- [x] **P-1:** **D-S4-B-APPROVE** in `DECISION_LOG.md`  

### Checkpoint P

- [x] `pytest -q` exit 0 (floor) — 310 passed, 1 skipped (2026-10-18)  
- [x] P-0 and P-1 done  

## Phase 1 — Ladder: level 1 common (EX-052)

- [x] **C-1:** `EX-052_macondo_level1_preregistration.md`  
- [x] **C-2:** Prefix panel — `EX-052_macondo_level1_20261951_10games.json`  
- [x] **C-3:** Results md + `S4_ladder_state.md`  

### Checkpoint C

- [x] **significant_win** → level1 **CLEARED**; continued C-4 batch  

## Phase 2 — Track B: EX-050

- [x] **B-1:** `EX-050_depth2_rust_s4_improve_preregistration.md`  
- [x] **B-2:** SC-RUN **PASS** (279.6 s conservative) — `EX-050_depth2_rust_probe_20262101_4games.json`  
- [x] **B-3:** Prefix **FAIL** (paired Δ +0.40) — `EX-050_depth2_rust_prefix_20262111_10games.json`  
- [x] **B-4:** **NO_ADOPT** — **D-S4-EX050**  
- [x] **B-5:** Re-probe level5 — **EX-069** **significant_win** (**D-S4-L5-D2**); also **EX-068** trials=8 ambiguous  

### Checkpoint B

- [x] Ladder re-probe **significant_win** on level5 (depth-2 ladder kwargs)  

## Phase 3 — Further rungs

- [x] **C-4:** EX-053–059 batch — see `EX-S4-CLIMB_ladder_batch_results.md`  
- [x] **C-5:** Full smoke `validate_macondo_cgp_all_bots.py` (no `--fast-only`) exit 0 (~124 s)  
- [x] **S4-TOP:** **Deferred** to `MITSAKE-STRONGEST` (M-6+); simming harness unblocked — `EX-061_simming_unblock_results.md`  

## Completed (other initiative)

Track **A** (`S4-A-cgp-oracle`): **COMPLETE** — session57 checkpoint.
