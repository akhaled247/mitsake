# EX-105 — NWL23 formal rung 1: klv2-aligned search rollout

**Date:** 2026-10-18  
**Precedes:** code fix routing NWL23 `SearchAgent` off Rust rollout when `NWL23.klv2` is present (Rust used placeholder `TILE_LEAVE`).

## Hypothesis

Macondo `HASTY_BOT` equity uses NWL23.klv2; our Rust `search_choose` rollout did not. Python rollout with klv2 (via `leave_value`) improves mean spread vs `macondo-hasty-cgp` enough for **significant_win** on a new 10-game prefix.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Kwargs | champion: depth-1, trials=4, candidates=6, `reply_eval=max_score`, `rollout_utility=legacy`, guard on |
| `SCRABBLE_ENGINE` | `rust` (movegen native path; rollout Python when klv2 active) |
| Seeds | `20262481` … `20262490` |
| Games | 10 |

## Gates

S4 `classify_prefix_panel` defaults (unchanged).

**significant_win** → formal rung 1 **CLEARED** (ladder court kwargs unchanged; not default promotion without adoption EX).
