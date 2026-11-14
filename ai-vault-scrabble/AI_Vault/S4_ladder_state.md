# S4 Macondo ladder state

Updated: 2026-11-14 (M595 and M598 capfill packages passed absolute EX-182 significant_win; relative adoption unresolved; champion/default retained)

## NWL23 re-climb (`NWL23-MACONDO-ELITE`)

| Field | Value |
| --- | --- |
| Lexicon | NWL23 default |
| `ladder_search_depth` | **2** in the lead panel court; global champion defaults unchanged |
| **Formal ladder head** | Rung 13 **CLEARED** for tested M595 and M598 packages. M595 budget96: +58.4 (95% CI [+11.33,+105.47]); M598 capfill: +95.45 [+38.84,+152.06]. The current union control also passed absolute significant_win in both confirms. M598 relative capfill-minus-union was +32.40, t95 [-39.57,+104.37], inconclusive; no adoption inference or default change. |
| **Ladder court kwargs** | EX-182 lead: Rust depth 2, 1200ms, candidates 12, trials 8, equity_score_union, uniform racks, score inner evaluation, spread objective, exact threshold 6; no equity floor. After EX-239, exploration may use integrated packages up to 6000ms per decision, with an 8-hour effort ceiling, 2-hour 5-game screen arms, and 4-hour paired 20-game confirms. Promotion remains frozen. |
| Lua HASTY (non-formal) | EX-092/097/098 — historical; do not use for NWL23 formal clear |
| Probes through level5 | EX-093–096 (several **significant_win**); do **not** substitute for clearing rung 1 |
| Level5-prob | EX-096 **ambiguous** (+2.2); formal re-probe deferred until rung 1 cleared |
| Next | M-301 replacement-test seeds `20265956-20265963` remain sealed. EX-277 screen seeds `20266109-20266113` consumed; conditional seeds `20266114-20266138` retired unused. EX-278 preregistration was superseded before panel; seeds `20266139-20266168` are retired unused. M-310 observation seeds `20266169-20266188` are reserved; M-311 executes the collection. M595 seeds 20270233?20270252 spent; M596 reserved 20270253?20270272 for paired adoption evidence. M598 seeds 20270278-20270297 spent; M599 cross-opponent screen reserved on 20270298-20270302. Next fresh seed 20270303. EX-182 remains the official court. |

| Rung | Opponent | NWL23 status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty-cgp` | **CLEARED** | EX-122 |
| 1′ | `macondo-hasty` (lua) | **not formal court** | EX-092, EX-097, EX-098 |
| 2 | `macondo-no-leave` | **CLEARED** | EX-126 |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | D-S4-HPEG |
| 4–7 | level1–4 common | **CLEARED** | EX-128–131 |
| 8–11 | level1–4 prob | **CLEARED** | EX-132–134, EX-137 |
| 12 | `macondo-level5-prob` | **CLEARED** | EX-151 **+58.7** (CI **+23.0** to **+94.4**); EX-152 confirm **+82.8** (CI **+6.4** to **+159.2**). Panel court: depth-2 @ 1200 ms, k=8, no equity floor |
| 13 | `macondo-simming` | **CLEARED** | M595 exact EX-182 confirm: adaptive E4+S8 +58.4 (95% CI [+11.33,+105.47]), 12?8. Current union control also significant-win. Candidate-vs-control contrast was descriptive only; champion/default unchanged. See M595 report/amendment. |
| 14+ | simming variants / elite | **deferred** | Rung 13 cleared by M595; proceed only after the current champion/adoption baseline and next opponent are reconciled under the post-rung roadmap. |

```text
LOOP|initiative=NWL23-LADDER|cleared_through=rung13|formal_head=post-rung13|court=EX-182
```

---

## ENABLE legacy (`S4-CLIMB-IMPROVE`)

Updated: 2026-11-06 session 174 (rung 13 remains BLOCKED; EX-277 paired screen disposed)

## Summary

| Field | Value |
| --- | --- |
| Initiative | `S4-CLIMB-IMPROVE` |
| Cleared (fast bots) | HASTY, NO_LEAVE, level1–4 common, level1–4 prob, **level5-prob** (EX-069 depth-2 kwargs) |
| SKIP | `macondo-hasty-plus-eg` (**D-S4-HPEG**) |
| **BLOCKED** | Simming + `macondo-fast-ml` (**D-S4-SIMMING-DATA**) |
| Champion default | depth-1 rust 6×4 legacy (unchanged) |

## Rung table

| Rung | Opponent | Status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty` | **CLEARED** | EX-049 |
| 2 | `macondo-no-leave` | **CLEARED** | EX-051 |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | D-S4-HPEG |
| 4–7 | level1–4 common | **CLEARED** | EX-052–055 |
| 8–11 | level1–4 prob | **CLEARED** | EX-056–059 |
| 12 | `macondo-level5-prob` | **CLEARED** | EX-069 (depth-2 @ 1200 ms); EX-060 ambiguous on depth-1 |
| 13–17 | simming / fast-ml | **BLOCKED** | EX-061; missing `leaves.klv2` |
| 18 | elite | **Deferred** | per S4 spec |

## Loop

```text
LOOP|initiative=S4-CLIMB-IMPROVE|open_tasks=0|last_gate=pytest|s4_top=BLOCKED|cleared_through=level5-prob
```
