# Todo: Mitsake strongest engine (Macondo + depth compare)

**Initiative:** `MITSAKE-STRONGEST`  
**Plan:** [`plan-mitsake-strongest-archived.md`](plan-mitsake-strongest-archived.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)

```text
LOOP|initiative=MITSAKE-STRONGEST|status=SUPERSEDED|successor=NWL23-MACONDO-ELITE
```

> Completed tracks: [`todo-s4-climb-improve-archived.md`](todo-s4-climb-improve-archived.md), [`todo-engine-strength-archived.md`](todo-engine-strength-archived.md).

## Phase M-0 — Confirm depth policy

- [x] **M-0:** EX-080 — paired d1 vs d2 vs `macondo-level5-prob`, seeds `20262191+`  
  - **Result:** **ambiguous** (mean Δ **+5.9**); see `EX-080_depth_compare_level5_results.md`  

### Checkpoint M-0

- [x] `ladder_search_depth` documented → **ambiguous**; simming climb uses champion **depth-1** unless a later compare is CONTINUE  

## Phase M-1 — Unblock strongest bots

- [x] **M-1:** ENABLE1 leaves via `scripts/vendor_macondo_enable1_leaves.py` (NWL23 borrow)  
- [x] **M-2:** Seed block `20262191+` / `20262201+` in `benchmark-seeds.md`  
- [x] **M-3:** EX-061 unblock — `EX-061_simming_unblock_results.md`; pytest + fast CGP smoke exit 0  

### Checkpoint M-1

- [x] Simming opponent reachable in full game (with endgame NO_EG fallback)  
- [x] Pytest floor green (**319** passed, 2026-10-18)  

## Phase M-2 — Paired Macondo depth harness

- [x] **M-4:** `scripts/ex_macondo_depth_compare.py` + `tests/test_ex_macondo_depth_compare.py`  
- [x] **M-5:** EX-080 prereg pattern for simming EX-081+  

### Checkpoint M-2

- [x] One command runs paired compare for arbitrary `--macondo-opponent`  

## Phase M-3 — Simming ladder (depth policy applied)

| Rung | Opponent id | Task id | Status |
| --- | --- | --- | --- |
| 1 | `macondo-simming` | **M-6** | **IN FLIGHT** — EX-081 (`20262201+`) |
| 2 | `macondo-simming-no-eg` | **M-7** | pending |
| 3 | `macondo-simming-infer` | **M-8** | pending |
| 4 | `macondo-simming-infer-no-eg` | **M-9** | pending |
| 5 | `macondo-fast-ml` | **M-10** | pending |

- [ ] **M-6:** EX-081 — prefix vs `macondo-simming` (`EX-081_macondo_simming_preregistration.md`)  
- [ ] **M-7:** EX-082 — `macondo-simming-no-eg`  
- [ ] **M-8:** EX-083 — `macondo-simming-infer`  
- [ ] **M-9:** EX-084 — `macondo-simming-infer-no-eg`  
- [ ] **M-10:** EX-085 — `macondo-fast-ml`  

### Checkpoint M-3 (S4-TOP)

- [ ] Significant win vs hardest default-level CGP opponent  

## Phase M-4 — Elite

- [ ] **M-11:** EX-086 — `macondo-elite`  
- [ ] **M-12:** Adoption decision (`D-MITSAKE-*`)  

## Phase M-5 — Guardrail

- [ ] **M-13:** Optional heuristic 4-game sanity when adopting depth-2 default  

## Deferred

- [ ] Quackle opponent path (**D-S3-Q**)  
- [ ] Heuristic +8 unpaired CI as promotion court  
