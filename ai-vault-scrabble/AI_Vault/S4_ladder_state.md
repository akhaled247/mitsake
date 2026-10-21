# S4 Macondo ladder state

Updated: 2026-10-20 session 75 (rung 13 **BLOCKED**; confirm tree **D-NWL23-SIM-HALT-CONFIRM**)

## NWL23 re-climb (`NWL23-MACONDO-ELITE`)

| Field | Value |
| --- | --- |
| Lexicon | NWL23 default |
| `ladder_search_depth` | **1** (EX-091 ambiguous) |
| **Formal ladder head** | Rung 13 **BLOCKED**; best confirm-tree panel **EX-173** **−14.1** (CI **−92.2** to **+64.0**); best long-8 estimate **EX-166** **−11.9** (CI crosses 0) |
| **Ladder court kwargs** | `equity_lead_floor=1e9` (`NWL23_EQUITY_STATIC_LEAD_FLOOR`); NWL23 klv2 equity without TW exposure |
| Lua HASTY (non-formal) | EX-092/097/098 — historical; do not use for NWL23 formal clear |
| Probes through level5 | EX-093–096 (several **significant_win**); do **not** substitute for clearing rung 1 |
| Level5-prob | EX-096 **ambiguous** (+2.2); formal re-probe deferred until rung 1 cleared |
| Next | Resume only via new `EX-###` after **D-NWL23-LADDER-HALT**; harness: `--search-reply-eval` / `--search-rollout-utility` |

| Rung | Opponent | NWL23 status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty-cgp` | **CLEARED** | EX-122 |
| 1′ | `macondo-hasty` (lua) | **not formal court** | EX-092, EX-097, EX-098 |
| 2 | `macondo-no-leave` | **CLEARED** | EX-126 |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | D-S4-HPEG |
| 4–7 | level1–4 common | **CLEARED** | EX-128–131 |
| 8–11 | level1–4 prob | **CLEARED** | EX-132–134, EX-137 |
| 12 | `macondo-level5-prob` | **CLEARED** | EX-151 **+58.7** (CI **+23.0** to **+94.4**); EX-152 confirm **+82.8** (CI **+6.4** to **+159.2**). Panel court: depth-2 @ 1200 ms, k=8, no equity floor |
| 13 | `macondo-simming` | **BLOCKED** | EX-153 **crushed**; union **EX-162** **−37.1** ambiguous; lead confirm **EX-171** **−20.2**, main **EX-172** **−31.6**, backup **EX-173** **−14.1** — all ambiguous (**D-NWL23-SIM-HALT-CONFIRM**) |
| 14+ | simming variants / elite | **deferred** | Until rung 13 clear or disposition skip |

```text
LOOP|initiative=NWL23-LADDER|cleared_through=level5-prob|formal_head=rung13|court=EX-151-panel-only
```

---

## ENABLE legacy (`S4-CLIMB-IMPROVE`)

Updated: 2026-10-18 (`S4-CLIMB-IMPROVE` session)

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
