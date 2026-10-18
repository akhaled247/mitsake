# S4 Macondo ladder state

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
