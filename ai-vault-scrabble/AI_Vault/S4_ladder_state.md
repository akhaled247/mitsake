# S4 Macondo ladder state

Updated: 2026-11-06 session 175 (rung 13 remains BLOCKED; M-310 collection registered)

## NWL23 re-climb (`NWL23-MACONDO-ELITE`)

| Field | Value |
| --- | --- |
| Lexicon | NWL23 default |
| `ladder_search_depth` | **2** in the lead panel court; global champion defaults unchanged |
| **Formal ladder head** | Rung 13 **BLOCKED**. EX-277 treatment +9.0 (95% CI [-64.41, +82.41]), control +59.8 ([-24.01, +143.61]), paired -50.8 (95% paired CI [-193.33, +91.73]); treatment used 27.28% less measured search time, failing the preregistered 5% compute-match gate. No confirm or promotion. EX-182 significant-win requirement is unchanged. |
| **Ladder court kwargs** | EX-182 lead: Rust depth 2, 1200ms, candidates 12, trials 8, equity_score_union, uniform racks, score inner evaluation, spread objective, exact threshold 6; no equity floor. After EX-239, exploration may use integrated packages up to 6000ms per decision, with an 8-hour effort ceiling, 2-hour 5-game screen arms, and 4-hour paired 20-game confirms. Promotion remains frozen. |
| Lua HASTY (non-formal) | EX-092/097/098 — historical; do not use for NWL23 formal clear |
| Probes through level5 | EX-093–096 (several **significant_win**); do **not** substitute for clearing rung 1 |
| Level5-prob | EX-096 **ambiguous** (+2.2); formal re-probe deferred until rung 1 cleared |
| Next | M-301 replacement-test seeds `20265956-20265963` remain sealed. EX-277 screen seeds `20266109-20266113` consumed; conditional seeds `20266114-20266138` retired unused. EX-278 preregistration was superseded before panel; seeds `20266139-20266168` are retired unused. M-310 observation seeds `20266169-20266188` are reserved; M-311 executes the collection. Next fresh strength seed `20266189`. Promotion remains frozen on EX-182. |

| Rung | Opponent | NWL23 status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty-cgp` | **CLEARED** | EX-122 |
| 1′ | `macondo-hasty` (lua) | **not formal court** | EX-092, EX-097, EX-098 |
| 2 | `macondo-no-leave` | **CLEARED** | EX-126 |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | D-S4-HPEG |
| 4–7 | level1–4 common | **CLEARED** | EX-128–131 |
| 8–11 | level1–4 prob | **CLEARED** | EX-132–134, EX-137 |
| 12 | `macondo-level5-prob` | **CLEARED** | EX-151 **+58.7** (CI **+23.0** to **+94.4**); EX-152 confirm **+82.8** (CI **+6.4** to **+159.2**). Panel court: depth-2 @ 1200 ms, k=8, no equity floor |
| 13 | `macondo-simming` | **BLOCKED** | No significant-win confirm. EX-276 paired screen was ambiguous and failed matched compute; no confirm or guardrail. Formal promotion remains frozen on EX-182. See EX-276 results. |
| 14+ | simming variants / elite | **deferred** | Until rung 13 significant-win confirm |

```text
LOOP|initiative=NWL23-LADDER|cleared_through=level5-prob|formal_head=rung13|court=EX-151-panel-only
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
