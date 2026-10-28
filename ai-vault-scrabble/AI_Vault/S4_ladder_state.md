# S4 Macondo ladder state

Updated: 2026-10-27 session 113 (rung 13 remains **BLOCKED**; EX-220/221 screens crushed, no promotion)

## NWL23 re-climb (`NWL23-MACONDO-ELITE`)

| Field | Value |
| --- | --- |
| Lexicon | NWL23 default |
| `ladder_search_depth` | **1** (EX-091 ambiguous) |
| **Formal ladder head** | Rung 13 **BLOCKED**; best 10g confirms EX-178 **+21.9** / EX-182 **+15.3** remain ambiguous. EX-220/221 5g screens crushed; neither promotes. |
| **Ladder court kwargs** | `equity_lead_floor=1e9` (`NWL23_EQUITY_STATIC_LEAD_FLOOR`); NWL23 klv2 equity without TW exposure |
| Lua HASTY (non-formal) | EX-092/097/098 — historical; do not use for NWL23 formal clear |
| Probes through level5 | EX-093–096 (several **significant_win**); do **not** substitute for clearing rung 1 |
| Level5-prob | EX-096 **ambiguous** (+2.2); formal re-probe deferred until rung 1 cleared |
| Next | EX-222 public-play-conditioned rack posterior; preregistered seeds `20263901`-`20263920` |

| Rung | Opponent | NWL23 status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty-cgp` | **CLEARED** | EX-122 |
| 1′ | `macondo-hasty` (lua) | **not formal court** | EX-092, EX-097, EX-098 |
| 2 | `macondo-no-leave` | **CLEARED** | EX-126 |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | D-S4-HPEG |
| 4–7 | level1–4 common | **CLEARED** | EX-128–131 |
| 8–11 | level1–4 prob | **CLEARED** | EX-132–134, EX-137 |
| 12 | `macondo-level5-prob` | **CLEARED** | EX-151 **+58.7** (CI **+23.0** to **+94.4**); EX-152 confirm **+82.8** (CI **+6.4** to **+159.2**). Panel court: depth-2 @ 1200 ms, k=8, no equity floor |
| 13 | `macondo-simming` | **BLOCKED** | Best 10g confirms remain EX-178 +21.9 / EX-182 +15.3 (ambiguous); EX-220 5g −56.0 crushed; EX-221 5g −101.4 crushed. No `significant_win`. |
| 14+ | simming variants / elite | **deferred** | Until rung 13 clear or disposition skip |

```text
LOOP|initiative=NWL23-LADDER|cleared_through=level5-prob|formal_head=rung13|court=EX-151-panel-only
```

---

## ENABLE legacy (`S4-CLIMB-IMPROVE`)

Updated: 2026-10-27 session 113 (rung 13 remains **BLOCKED**; EX-220/221 screens crushed, no promotion)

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
