# EX-032 results — heuristic trajectory, stopped at the runtime gate

Preregistration: `EX-032_stage_margin_cost_preregistration.md`. The gate formula was not changed after the pilot.

## Checked before the pilot

- Seeds `20261510`–`20261527`: pilot `20261510`–`20261511`, main `20261512`–`20261527` (16 games). The script refuses to run if that span changes.
- Endpoint unchanged from EX-031: `margin = delta(S) − delta(H)` after the move and one `HeuristicAgent` reply. Positive favors search. Exact-solver rows stay out of the primary mean.
- Stages: opening ≥ 81, early 50–80, middle 25–49, late 1–24, bag empty 0. A stage needs 8 games and 20 primary positions. The overall sample needs 8 games and 30 positions.
- Champion defaults: 6 candidates, 4 trials, depth 1, legacy, max_score, both sampling flags false.

## Measured cost

`SCRABBLE_NATIVE=1 python scripts/ex032_stage_margin.py pilot`

The wall includes lexicon load, both games, and the replay of game 0. It does not reuse EX-031's 67 s/game figure.

| Piece | Seconds |
| --- | --- |
| Lexicon load | 1.860 |
| Game seed 20261510, including replay | 66.402 |
| Replay alone | 3.766 |
| Game seed 20261511 | 38.326 |
| Total pilot wall | 106.588 |

Per-game average inside that wall: 53.294 s. Locked projection `(106.588 / 2) * 16 * 1.5` = **1279.06 s**. Projection plus pilot = **1385.64 s**, above 1200 s.

`python scripts/ex032_stage_margin.py main` wrote the stop file and played no games.

## What the pilot is not

Both games ended by playout (25 and 23 plies). 48 rows, 0 invalid, 1 exact-solver row. Approximate-row counts: opening 3, early 15, middle 10, late 14, bag empty 5. Two games cannot meet the 8-game minimum, so no stage label is assigned. Margins are not reported.

## Decision

**STOPPED_AT_RUNTIME_GATE.** No adoption. Champion unchanged.

Next id: EX-033, main sample of 10 games. Ten is the largest main count that still passes this same gate if the next pilot is as slow as two copies of the 66.4 s game. That arithmetic uses the clock, not the margins. Seeds `20261510`–`20261527` stay unused for that sample.

## Tests

`python -m pytest tests/test_ex031_stage_margin.py tests/test_ex032_stage_margin.py -q --tb=short`. Exit 0. 15 passed. Engine modules were not changed.
