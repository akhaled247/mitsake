# EX-122 — NWL23 equity-static root vs `macondo-hasty-cgp`

**Preregistered:** 2026-10-18 (session 68)

## Hypothesis

`BestPlay(HASTY_BOT)` is static equity-1. Rollout with `max_score` reply **overrides** equity rank-1 and injects model bias (level-0 reply vs level-1 opponent). Setting `equity_lead_floor` above any realistic rollout lead forces the equity-ranked root — **policy alignment** not deeper search.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Seeds | `20262731`–`20262740` |
| Knob | `search_equity_lead_floor=1e9` |
| Other | champion 6×4 depth-1; NWL23 klv2 equity (no TW exposure) |

## Gate

`significant_win` → rung 1 cleared pending confirm EX-123.
