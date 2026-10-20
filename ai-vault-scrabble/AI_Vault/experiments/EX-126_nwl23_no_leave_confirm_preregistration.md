# EX-126 — NWL23 rung 2 confirm vs `macondo-no-leave`

**Preregistered:** 2026-10-18 (session 69; triggered by EX-125 **ambiguous**)

## Trigger

EX-125 mean **+45.5**, 95% CI lower **−6.6** → `ambiguous`. Same court kwargs; new seed block only.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-no-leave` |
| Seeds | `20262781`–`20262790` (10 games) |
| Court | identical to EX-125 (`equity_lead_floor=1e9`, 6×4 depth-1, NWL23) |
| Backend | `SCRABBLE_ENGINE=rust` |

## Gate

`significant_win` required to mark rung 2 **CLEARED** (with EX-125 as supporting prior). If still ambiguous → EX-127 main 20g @ `20262791+`.
