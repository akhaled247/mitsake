# EX-102 — NWL23 formal rung 1: `reply_eval=max_equity` vs `macondo-hasty-cgp`

Status: **preregistered** (before run)

## Hypothesis

EX-101 (`equity_minus_reply_score` rollout) remained **ambiguous** negative (−24.6). Full **max_equity** reply mode scores `equity(our) − equity(reply)` and may better track `BestPlay(HASTY_BOT)` when both sides use NWL23 klv2.

**Single knob:** `reply_eval=max_equity` (rollout_utility ignored per SearchAgent contract). Depth-1 @ 2500 ms, trials=4, candidates=6.

## Protocol

- `--search-reply-eval max_equity`
- Opponent: `macondo-hasty-cgp`; `SCRABBLE_ENGINE=rust`

## Seeds

`20262441` … `20262450`

## Non-goals

No default promotion; ENABLE EX-036 heuristic result does not bind this Macondo panel.
