# EX-031 results — stage margin, stopped at the runtime gate

Preregistration: `EX-031_stage_margin_preregistration.md`. Criteria in that file were not changed after the pilot.

## Decision

**STOPPED_AT_RUNTIME_GATE.** No adoption (D-031). The main sample was not started. Pilot margins are not a strength result and are not reported here.

## What ran

Native (`SCRABBLE_NATIVE=1`) pilot only. Command:

`SCRABBLE_NATIVE=1 python scripts/ex031_stage_margin.py pilot`

Then the locked main check:

`SCRABBLE_NATIVE=1 python scripts/ex031_stage_margin.py main`

That check wrote the stop artifact and did not play games. The process then raised `KeyError: wall_seconds` while printing. The stop file was already on disk. The print now uses a missing-key default. That edit does not change the gate.

| Item | Value |
| --- | --- |
| Pilot wall | 134.297 s |
| Pilot games | 2 (seeds 20261431, 20261432) |
| Projection `(pilot_wall / 2) * 16 * 1.5` | 1611.56 s |
| Projection + pilot | 1745.86 s |
| Ceiling | 1200 s |
| Main games played | 0 |
| Invalid pilot rows | 0 |
| Exact-solver pilot rows | 1 |
| Pilot ends | both `playout` (29 and 33 plies) |

Coverage, not an effect: opening 3, early 20, middle 19, late 14, bag-empty approximate 5, bag-empty exact 1. Two games cannot meet the 8-game stage minimum.

Replay fingerprints matched on both pilot games.

## Git

Registration snapshot was `bdd88d6` with a dirty tree. During the pilot the vault commit `4ee5c1e` landed (`more hypotheses, none helped search >> heuristic`). It adds the EX-027–EX-030 notes and does not change `agents.py`. The stop artifact records `4ee5c1e`, dirty. Champion defaults were re-checked after that commit: depth 1, legacy, max_score, exact on, sampling flags off, 6 candidates, 4 trials.

## Answers

1. Stage differences were not estimated. The main sample did not run.
2. No stage shows benefit or harm under the locked labels.
3. No. The pilot has 2 games. The minimum is 8.
4. Extra search is not justified by this experiment.
5. Next id: EX-032, a cheaper position sample with the same endpoint. Do not shrink EX-031 after the fact, and do not pool these two pilot games into a later mean.
6. Match win rate is unknown. This id did not play a strength match.
7. The champion was left unchanged.

## Tests

`python -m pytest tests/test_ex031_stage_margin.py -q --tb=line` from `ai-vault-scrabble`. Exit 0. 10 passed. Engine modules were not changed, so the full suite was not re-run.
