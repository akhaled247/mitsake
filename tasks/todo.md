# Todo: NWL23 migration + Macondo ladder

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) — **Phase N-Rung2**  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)

```text
LOOP|initiative=NWL23-MACONDO-ELITE|status=ACTIVE|open_tasks=6|phase=N-Rung2|gate=PASS|tests=342
```

## Completed (infra + rung 1)

- [x] N-0 … N-11 — [`archive/todo-nwl23-ladder-open.md`](archive/todo-nwl23-ladder-open.md)
- [x] **N-26:** NWL23 equity alignment + EX-121 dual pool
- [x] **N-27:** EX-122 — rung 1 `macondo-hasty-cgp` **CLEARED**

---

## Phase N-Rung2 — `macondo-no-leave`

### Task N-28: Preregister EX-125 + register seeds

**Description:** Lock hypothesis, court kwargs, seeds, and gate rules before any panel run.

**Acceptance criteria:**
- [ ] `AI_Vault/experiments/EX-125_nwl23_no_leave_ladder_preregistration.md` exists (single knob: `equity_lead_floor=1e9`; opponent `macondo-no-leave`)
- [ ] `docs/plan/benchmark-seeds.md` row for EX-125 (`20262771`, 10 games)
- [ ] `EXPERIMENT_REGISTRY.md` entry stub or row for EX-125

**Verification:**
- [ ] Prereg written before JSON artifact timestamp
- [ ] Seeds not reused from EX-122–124 blocks

**Dependencies:** N-27  
**Scope:** S (docs only)

---

### Task N-29: Run EX-125 prefix panel

**Description:** Execute 10-game search vs `macondo-no-leave` with ladder court kwargs via `s4_macondo_climb.py`.

**Acceptance criteria:**
- [ ] Artifact `bench-external/EX-125_nwl23_no_leave_20262771_10games.json` exists
- [ ] JSON records `search_equity_lead_floor`, lexicon `nwl23`, opponent id
- [ ] Driver prints `gate` + `mean_spread`

**Verification:**
- [ ] `classify_prefix_panel` label recorded in results md (next task)
- [ ] Macondo smoke: `validate_macondo_cgp_compat.py` if panel errors

**Dependencies:** N-28  
**Scope:** S (run only)

**Command:** see `tasks/plan.md` Phase N-Rung2

---

### Task N-30: Publish EX-125 results + disposition

**Description:** Write results md, gate label, and decision implication (clear vs stuck).

**Acceptance criteria:**
- [ ] `EX-125_nwl23_no_leave_ladder_results.md` with mean spread, CI, score_rate, wall, gate
- [ ] If **significant_win:** state rung 2 **CLEARED** pending N-31
- [ ] If **ambiguous:** preregister EX-126 confirm (`20262781+`) or EX-127 main (`20262791+`) in same session doc—do not rerun with tweaked kwargs under EX-125

**Verification:**
- [ ] Metrics match JSON (no hand-entered spread)

**Dependencies:** N-29  
**Scope:** XS

---

### Task N-30b (conditional): Confirm or main if EX-125 ambiguous

**Description:** Only if N-29 gate is `ambiguous`. New prereg + new seeds; same court kwargs.

**Acceptance criteria:**
- [ ] New `EX-###` prereg + results + JSON
- [ ] Gate **significant_win** before marking rung cleared

**Dependencies:** N-30 (trigger: ambiguous)  
**Scope:** M

---

### Task N-31: Update ladder state + decision log

**Description:** Vault truth for formal climb position.

**Acceptance criteria:**
- [ ] `S4_ladder_state.md`: rung 2 row **CLEARED** with EX-125 evidence (or **BLOCKED** with halt note)
- [ ] `DECISION_LOG.md`: `D-NWL23-RUNG2-CLEAR` or improvement-halt entry if failed
- [ ] `benchmark-opponents.md` rung 2 NWL23 status updated if cleared

**Dependencies:** N-30 (or N-30b if run)  
**Scope:** S

---

### Task N-32: Session checkpoint + replan rung 3

**Description:** Close slice for external reviewer; open next vertical slice (SKIP rung 3 HPEG → `macondo-level1-common`).

**Acceptance criteria:**
- [ ] `session_checkpoints/2026-10-18-session*-nwl23-rung2*.md` with `DONE` packet
- [ ] `tasks/todo.md` next phase tasks drafted for rung 4 (`macondo-level1-common`) or improvement loop if blocked

**Verification:**
- [ ] `pytest` exit 0 if any code changed in phase

**Dependencies:** N-31  
**Scope:** XS

---

## Checkpoint: After N-28–N-31 (happy path)

- [ ] EX-125 **significant_win** on prefix
- [ ] Rung 2 cleared in `S4_ladder_state.md`
- [ ] Champion **default** unchanged (`CHAMPION_REGISTRY`)
- [ ] Full suite: `cd ai-vault-scrabble && python -m pytest --tb=line --override-ini addopts= -q`

## Open questions

- None for EX-125 (court kwargs fixed). If prefix **crushed**, next plan slice is a **new** improvement EX—not bundled here.
