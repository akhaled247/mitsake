# EX-033 — Same one-ply margin, 10-game main sample

Status: **COMPLETE**. The text below is the pre-measurement registration. Sample size and stage minimums were not changed after the pilot or the main sample. No champion change is authorized.

EX-032 stopped because its measured pilot did not fit 16 main games (D-032). This id does not reuse EX-032 rows or seeds.

## Locked analysis

Same endpoint, sign, population, stage bins, and labels as EX-031 / EX-032.

- `margin = delta(S) − delta(H)`. Positive favors Policy S.
- Policy H: `HeuristicAgent`. Policy S: champion `SearchAgent` per position, `decision_trace=True` for recording only, seed `game_seed * 1009 + ply`, 6 candidates, 4 trials, depth 1, legacy, max_score, exact endgame on, both sampling flags false.
- Stages: opening ≥ 81, early 50–80, middle 25–49, late 1–24, bag empty 0 (approximate rows only). Exact-solver rows are diagnostic.
- A stage is adequate only at 8 distinct games and 20 primary positions. Otherwise `UNDERPOWERED`. Overall minimum: 8 games and 30 positions.
- Game-cluster bootstrap, 2000 draws, seed `20261630`, leave-one-out sign flip, the same four stage differences, practical mean bar 1.0.
- Trajectory: `HeuristicAgent` versus `HeuristicAgent`. One `SearchAgent.choose` per position, inside the analysis. Replay pilot index 0 only.

## Why 10 games

EX-032's measured wall was 106.588 s for 2 games (lexicon 1.860 s, replay 3.766 s, game clocks 66.402 s and 38.326 s). The 16-game projection was 1279 s.

The slow game clock was 66.402 s and included the 3.766 s replay, so the analysis portion was about 62.6 s. A pessimistic next pilot is two such games plus one lexicon load and one replay: about 131 s. Then:

| Main games | `(pilot / 2) * N * 1.5 + pilot` at 131 s |
| --- | ---: |
| 12 | 1308 s |
| 10 | 1112 s |
| 8 | 917 s |

Ten is the largest main count that stays under 1200 s in that pessimistic clock. It is not a cut made after seeing margins. The adequacy rule stays at 8 games, so a stage missing three of the ten games is underpowered.

## Sample and gate

| Role | Seeds | Games | Decision |
| --- | --- | --- | --- |
| Pilot | `20261610`, `20261611` | 2 | No |
| Main, only if the gate passes | `20261612`–`20261621` | 10 | Yes |
| Bootstrap | `20261630`, 2000 draws | — | Interval only |
| Held-out, not run | `20261640`–`20261649` | 10 | Later confirmation only |

Game seed = `20261610 + index`. Do not use `20261510`–`20261527`, `20261431`–`20261448`, `20261480`–`20261495`, `20261120`, or `20261310`.

After the pilot, `projected = (pilot_wall / 2) * 10 * 1.5`. `pilot_wall` includes lexicon load, both games, and the one replay. If `projected + pilot_wall > 1200`, do not start the main sample. Do not reduce 10 after seeing margins. Do not stop the main loop because early games look positive or negative. If the running total would pass 1200 s before the next game, stop and mark `STOPPED_AT_RUNTIME_GATE`; partial games are not a success sample.

Backend `SCRABBLE_NATIVE=1`. Lexicon ENABLE. No champion change.
