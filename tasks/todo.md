# Todo: S4 ladder climb + Track B improvement loop

**Initiative:** `S4-CLIMB-IMPROVE`  
**Plan:** [`tasks/plan.md`](plan.md)  
**Owner:** Track B approved 2026-10-18 (in-thread)

```text
LOOP|initiative=S4-CLIMB-IMPROVE|open_tasks=11|phase=P-0|constraints=CONSTRAINTS.md
```

## Phase 0 — Bootstrap

- [ ] **P-0:** Register EX-052 seeds `20261951`–`20261960` in `docs/plan/benchmark-seeds.md`  
  - **Accept:** Block listed under S4 ladder panels before EX-052 prereg cites it  
  - **Verify:** File diff; seed not on forbidden list  
  - **Files:** `docs/plan/benchmark-seeds.md`  
  - **Scope:** S

- [x] **P-1:** Record **D-S4-B-APPROVE** in `ai-vault-scrabble/AI_Vault/DECISION_LOG.md`  
  - **Accept:** Row states Track B (EX-050 lane) approved for improvement loop when ladder stuck  
  - **Verify:** Read decision log  
  - **Files:** `DECISION_LOG.md`  
  - **Scope:** XS

### Checkpoint P

- [ ] `pytest -q` exit 0 (floor)  
- [ ] P-0 and P-1 done

## Phase 1 — Ladder: level 1 common (EX-052)

- [ ] **C-1:** Write `EX-052_macondo_level1_preregistration.md`  
  - **Accept:** Opponent `macondo-level1-common`, 10 games, `20261951+`, S4 gate thresholds fixed pre-run  
  - **Verify:** Prereg exists before JSON artifact  
  - **Files:** `AI_Vault/experiments/EX-052_*`  
  - **Scope:** S  
  - **Depends:** P-0

- [ ] **C-2:** Run prefix panel (`SCRABBLE_ENGINE=rust`, `--overwrite`)  
  - **Accept:** `bench-external/EX-052_*_10games.json` + console gate classification  
  - **Verify:** `s4_macondo_climb.py` or `ex043_macondo_panel.py` exit 0  
  - **Files:** artifact JSON only  
  - **Scope:** S (wall time)  
  - **Depends:** C-1

- [ ] **C-3:** Results md + `S4_ladder_state.md` update  
  - **Accept:** Gate (`significant_win` / `significant_loss` / `crushed` / etc.) and mean spread documented  
  - **Verify:** Human-readable results md matches JSON  
  - **Files:** `EX-052_*_results.md`, `S4_ladder_state.md`  
  - **Scope:** S  
  - **Depends:** C-2

### Checkpoint C

- [ ] If **significant_win** → mark level1 **CLEARED**; schedule next rung (C-4) or optional main on **new** seeds  
- [ ] If **stuck** → start Phase 2 (B-1); do **not** change champion from ladder panel alone

## Phase 2 — Track B: EX-050 (only if Checkpoint C = stuck)

- [ ] **B-1:** EX-050 prereg + new seed block in `benchmark-seeds.md`  
  - **Accept:** Depth-2 rust vs depth-1 control, heuristic, one intervention  
  - **Verify:** Prereg references `S3-D2_rust_depth2_design.md` / parity tests  
  - **Scope:** M  
  - **Depends:** Checkpoint C stuck

- [ ] **B-2:** SC-RUN 4+4 timing probe; conservative estimate ≤ 1200 s  
  - **Accept:** STOP documented if fail; no 40-game run  
  - **Verify:** Results md with wall times  
  - **Scope:** M  

- [ ] **B-3:** 10-game heuristic prefix (if B-2 pass)  
  - **Accept:** Paired Δ + CI in results md  
  - **Scope:** M  

- [ ] **B-4:** Adoption decision in `DECISION_LOG` / `CHAMPION_REGISTRY` if bar met  
  - **Accept:** **NO_ADOPT** default if bar not met  
  - **Scope:** S  

- [ ] **B-5:** Re-probe level1: **EX-053** prereg + new seeds (not `20261951` block)  
  - **Accept:** Same opponent, fresh seeds, C-2/C-3 repeated  
  - **Depends:** B-3 or B-4 complete  

### Checkpoint B

- [ ] Ladder re-probe **significant_win** → CLEARED; else iterate improvement (new EX id) or halt with evidence

## Phase 3 — Further rungs (after level1 cleared)

- [ ] **C-4:** Next opponent in `LADDER_ORDER` (level2 common, …) — new EX + seeds each time  
  - **Accept:** One opponent per EX; skip `macondo-hasty-plus-eg`  
  - **Scope:** M per rung  

- [ ] **C-5:** Before simming rungs: document timeout + smoke full `validate_macondo_cgp_all_bots.py` (no `--fast-only`)  
  - **Accept:** Prereg mentions sim wall risk  
  - **Scope:** S  

### Checkpoint S4-TOP

- [ ] Hardest default-level CGP rung cleared with **significant_win** artifacts  
- [ ] Elite / simming-only objectives explicitly deferred or spun to new spec slice

## Completed (other initiative)

Track **A** (`S4-A-cgp-oracle`): **COMPLETE** — see `tasks/plan.md` appendix and session57 checkpoint.
