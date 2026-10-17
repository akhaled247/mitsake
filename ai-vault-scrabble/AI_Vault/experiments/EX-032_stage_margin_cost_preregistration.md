# EX-032 — Same one-ply margin, cheaper position source

Status: **STOPPED_AT_RUNTIME_GATE**. The text below is the pre-measurement registration. The 16-game main sample was not started. Thresholds were not edited after the pilot. No champion change is authorized.

This id exists because EX-031 stopped at its runtime gate (D-031). It does not reuse EX-031 margins, seeds, or a smaller main sample under the old id.

## What stays locked from EX-031

Endpoint, sign, primary population, stage bins (including opening at bag ≥ 81), adequacy minimums (8 games and 20 positions per stage; 30 positions and 8 games overall), bootstrap method, leave-one-out sign flip, difference pairs, labels, practical mean bar of 1.0, and the rule that exact-solver rows are diagnostic only. See `EX-031_stage_margin_preregistration.md`. Those numerical bars are not refit here.

Policy H is `HeuristicAgent`. Policy S is a new champion `SearchAgent` per position (`decision_trace=True` for recording only), analysis seed `game_seed * 1009 + ply`, 6 candidates, 4 trials, depth 1, legacy, max_score, exact endgame on, both sampling flags false.

## What changes, and why

EX-031's native pilot was 134.297 s for 2 games. Each game searched every ply, searched again on the trajectory's search seat, and then replayed that trajectory. The locked projection was 1611.56 s, and projection plus pilot was 1745.86 s, above 1200 s.

EX-032 removes the two extra search passes:

- The trajectory is `HeuristicAgent` versus `HeuristicAgent`, alternate start (`index % 2 == 0` means player 0 is the recorded "first" seat; both seats use the heuristic). Later positions are heuristic-versus-heuristic positions. They are not champion-versus-heuristic positions. That is a sampling-frame limit, recorded before any EX-032 game.
- Policy S is still evaluated on every snapshot. That is the only `SearchAgent.choose` in the game loop.
- Replay fingerprints are checked for pilot index 0 only. EX-031 already matched fingerprints when a search seat was in the trajectory. This check covers the heuristic-only path. A mismatch stops the id as `INVALID`. Main games are not replayed.

## Sample

| Role | Seeds | Games | Decision |
| --- | --- | --- | --- |
| Pilot | `20261510`, `20261511` | 2 | No |
| Main, only if the gate passes | `20261512`–`20261527` | 16 | Yes |
| Bootstrap | `20261528`, 2000 draws | — | Interval only |
| Held-out, not run | `20261540`–`20261555` | 16 | Later confirmation only |

Game seed = `20261510 + index`.

Do not use `20261431`–`20261448` (EX-031 pilot and the unused main seeds) or `20261480`–`20261495` (EX-031 held-out). Do not use `20261120` or `20261310`.

## Runtime gate

Planning estimate, from structure rather than from EX-031 margins: EX-031 spent searches on analysis, trajectory, and replay. This design keeps analysis only, so a game should cost about half of an EX-031 game that also replayed, roughly 30–40 s. Pilot about 80 s. Main 16 × 40 × 1.5 = 960 s. Combined about 1040 s. This estimate can be wrong. The gate below is the stop rule.

After the pilot, `projected = (pilot_wall / 2) * 16 * 1.5`. If `projected + pilot_wall > 1200`, do not start the main sample. Disposition `STOPPED_AT_RUNTIME_GATE`. Do not reduce 16 after seeing margins. Do not add the EX-031 pilot rows.

Backend `SCRABBLE_NATIVE=1`. Lexicon ENABLE. Ceiling 1200 s for this id's pilot plus main.

## Confirmation

No threshold is fit on the EX-032 main sample. An adaptive policy is not enabled. A later confirmation uses `20261540`–`20261555` and its own preregistration.
