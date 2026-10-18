# EX-069 — S4 ladder: depth-2 @ 1200 ms re-probe vs level5-prob

Status: **preregistered** before run (after EX-068 still **ambiguous**).

## Hypothesis

Shallow **2-ply** lookahead (rust depth-2, cap **1200** ms, trials=4) improves mean spread vs `LEVEL5_PROBABILISTIC` enough for **significant_win** on a new 10-game prefix.

## Protocol

- `--search-rollout-depth 2 --search-rollout-depth-ms-cap 1200`
- Opponent: `macondo-level5-prob`
- `SCRABBLE_ENGINE=rust`

## Seeds

`20262121` … `20262130` (10 games).

## Gates

S4 `classify_prefix_panel` defaults (unchanged).
