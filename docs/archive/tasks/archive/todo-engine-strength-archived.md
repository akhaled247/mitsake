# Todo: P2 engine strength (champion promotion path)

**Initiative:** `P2-ENGINE-STRENGTH`  
**Plan:** [`plan-engine-strength-archived.md`](plan-engine-strength-archived.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)

```text
LOOP|initiative=P2-ENGINE-STRENGTH|open_tasks=0|phase=complete|last_gate=PASS|constraints=CONSTRAINTS.md
```

> S4 ladder work remains in [`tasks/todo.md`](todo.md). Lane 2 (**EX-072**) deferred until owner starts E-9.

## Phase 0 — Floor and baseline

- [x] **E-0:** Pytest floor green — **311 passed**, 1 skipped (2026-10-18)  
- [x] **E-1:** P0 remeasure — `EX-070_p0_rust_remeasure_*`; mean spread **+4.0**, wall **162.8 s**  

### Checkpoint E-A

- [x] Baseline documented (`EX-070_p0_rust_remeasure_results.md`)  
- [x] No champion default change  

## Phase 1 — Choose lane and preregister

- [x] **E-2:** Seeds `20262131+` / `20262171+` in `docs/plan/benchmark-seeds.md`  
- [x] **E-3:** `EX-071_trials8_preregistration.md`  
- [x] **E-4:** SC-RUN **PASS** — `EX-071_trials8_probe_results.md`  

### Checkpoint E-B

- [x] Prefix attempted (not SC-RUN fail)  

## Phase 2 — Heuristic panels (EX-071)

- [x] **E-5:** Prefix — paired Δ **−37.7**, gate **FAIL** (`EX-071_trials8_prefix_results.md`)  
- [x] **E-6:** Main — **skipped** per prereg (prefix fail)  
- [x] **E-7:** **NO_ADOPT** — **D-P2-EX071**  

### Checkpoint E-C

- [x] Next lane documented: **EX-072** (E-9+, not in E-0–E-8 scope)  

## Phase 3 — Optional validation

- [x] **E-8:** Macondo level5 stress — `EX-070_macondo_stress_results.md` (champion kwargs)  

## Phase 4 — Lane 2 fallback

- [ ] **E-9:** EX-072 prereg — **deferred** (EX-071 closed Lane 1)  
- [ ] **E-10:** EX-072 SC-RUN → main — **deferred**  

## Deferred / human

- [ ] **E-11:** Gated depth-2 (`EX-073`)  
- [ ] **E-12:** HY-003 rack inference  

## Completed (reference)

- EX-050, EX-068, EX-069 (S4); EX-070–071 (P2 slice 2026-10-18)
