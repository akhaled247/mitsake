# S4 Macondo ladder state

Updated: 2026-10-18 (Track A A-1–A-8 complete)

## Summary

| Field | Value |
| --- | --- |
| Initiative | `S4-macondo-ladder` + `S4-A-cgp-oracle` |
| Feasible ladder (CGP) | **HASTY** (Lua), **NO_LEAVE** (helper) |
| TOP cleared rung | **2** — `macondo-no-leave` (EX-051 prefix) |
| Next rung | `macondo-level1-common` (rung 3 **SKIP** per **D-S4-HPEG**) |
| Elite | **Deferred** (S4-5) |

## Rung table

| Rung | Opponent | Status | Evidence |
| --- | --- | --- | --- |
| 1 | `macondo-hasty` | **CLEARED** | EX-049 `20261901` 40 games |
| 2 | `macondo-no-leave` | **CLEARED** | EX-051 prefix `20261941` 10 games; gate **significant_win** |
| 3 | `macondo-hasty-plus-eg` | **SKIP** | **D-S4-HPEG** (upstream panic) |
| 4+ | level / simming | **oracle wired**; climb not started | A-8 smoke pass; `benchmark-opponents.md` |

## Engineering

- Helper: `docs/plan/macondo-cgp-bot.md`, binary `.tools/macondo-cgp-bot.exe`
- Smoke: `scripts/validate_macondo_cgp_bot.py`
- **D-S4-BLOCKED** superseded for rung 2 only (**D-S4-ORACLE-NL**)

## Loop

```text
LOOP|initiative=S4-A-cgp-oracle|gate=PASS|open_tasks=0|last_slice=A-8|last_gate=pytest+fast_smoke
```
