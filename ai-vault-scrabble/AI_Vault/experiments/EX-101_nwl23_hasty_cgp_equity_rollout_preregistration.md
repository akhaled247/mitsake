# EX-101 — NWL23 formal rung 1: `equity_minus_reply_score` vs `macondo-hasty-cgp`

Status: **preregistered** (before run)

## Hypothesis (level-k / MDP)

`HASTY_BOT` `BestPlay` on NWL23 uses leave-aware static equity. Champion rollout uses **legacy** utility with **max_score** reply — a level-0 model of a level-1 equity policy. That **model bias** can inflate perceived reply threat and depress root equity (cf. wrong reward in approximate dynamic programming).

**Single knob:** `rollout_utility=equity_minus_reply_score`, `reply_eval=max_score` unchanged, depth-1 @ 2500 ms, trials=4, candidates=6.

## Protocol

- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`
- `--search-rollout-utility equity_minus_reply_score`
- Opponent: `macondo-hasty-cgp`; `SCRABBLE_ENGINE=rust`; NWL23 default lexicon

## Seeds

`20262431` … `20262440` (10 games) — registered in `benchmark-seeds.md`.

## Gates

S4 `classify_prefix_panel` defaults (unchanged).

## Non-goals

No champion default change; no `max_equity` reply (separate EX if this fails); no depth-2; no trials change.
