# Session 69 — NWL23 formal ladder rungs 2–11 cleared; rung 12 blocked

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Strength (court: `equity_lead_floor=1e9`, rust unless noted)

| Phase | EX | Gate | Mean spread |
| --- | --- | --- | --- |
| Rung 2 | EX-125 / EX-126 | ambiguous → **significant_win** | +45.5 / **+103.5** |
| Rungs 4–7 | EX-128–131 | **significant_win** | +88.5 … +290.4 |
| Rungs 8–11 | EX-132–134, EX-137 | **significant_win** | EX-135 ambiguous → EX-137 +105.3 |
| Rung 12 | EX-136–142 | **BLOCKED** | best main +6.9 (20g); EX-141 rollout crushed |

## Decisions

- `D-NWL23-RUNG2-CLEAR`, `D-NWL23-RUNG12-HALT`

## Tests

`pytest` — see session DONE packet.

```text
DONE|session69|cleared=rungs2-11;blocked=level5-prob;ex=125-142;next=EX-143+improvement
```
