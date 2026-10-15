# EX-028 — Predicted reply reduction vs heuristic reply

Status: **preregistered** before any EX-028 replay, counterfactual reply, or correlation.

No match output existed for this id when this file was saved. EX-027 stays **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT**. Its prefix is not an input.

## Why this id

Three options were ranked by information per unit of compute before this file was saved. None of the ranks is a probability.

**A. Cheaper shared-rack match.** EX-027 profiles recorded 24 opponent reply generations on every fixture for both arms, and 24 vs 4 sample draws. Sharing racks does not remove reply work. The treatment prefix was slower than the control (48.73 s vs 37.16 s). A lower trial count or candidate count would be a new policy, not a rerun of HY-028. A strength answer still needs a 40-pair match under the +8 and CI rules. Past 40-pair intervals for sampling changes were wide. This option spends the budget on a match that the ceiling is meant to gate, and it answers a different hypothesis than EX-027.

**B. Finer ranking study of EX-026.** Winner changes are already measured: shared-rack notation differed on 60/109 rollout decisions, and the override rate moved from 0.596 to 0.413. The replay JSON stores the selected index, not a per-candidate rank vector. A margin or rank-correlation study needs another full rescore (native EX-026 wall 312 s, of which the shared rescore was 102 s). That is mechanism-only and mostly repeats a result already on disk.

**C. This experiment.** EX-026 already stores `reply_reduction` for the 65 independent overrides. It does not store the heuristic's true-rack reply to the move that was not played. Rebuilding the four EX-021 positions from recorded notations, then calling `HeuristicAgent` on each branch, does not rebuild the 6×4 trial tree. It separates two explanations of HY-026: the max-score penalty tracks the heuristic reply on the true rack, or the penalty is an artifact of sampled racks. That is the open mechanism question. It cannot establish playing strength.

C is the selected action. A and B stay unrun.

## Expectation

I expect the predicted reply reductions on search-to-move overrides to rank in the same direction as the heuristic's true-rack reply gap. I abandon that mechanism claim if the Spearman correlation is not positive. I do not promote any search flag from this file.

## Hypothesis

**HY-029.** On the EX-021 positions where champion search, with independent samples, overrode the equity-best move and search was the seat that moved, the stored predicted reply reduction and the one-ply reply-score gap produced by `HeuristicAgent` on the true rack have a positive Spearman correlation, and a game-cluster bootstrap 95% interval lies above 0.

## Mechanism

Champion trial value is `score - reply_score + leave`. `reply_score` is the max immediate score on a rack drawn from the unseen multiset. `HeuristicAgent` plays `equity` on the true rack. HY-026 showed that overrides predict a lower max-score reply than the equity move. HY-029 asks whether that gap shows up in the heuristic's actual reply score. A positive association supports the penalty as a description of this opponent on these positions. It does not show that the override raises match spread.

## One factor

There is no control arm and no treatment arm. Nothing in `SearchAgent` changes. The comparison is two numbers on the same stored positions:

| Quantity | Source |
| --- | --- |
| Predicted reply reduction | EX-026 `reply_reduction` (equity-best mean reply minus chosen mean reply). Positive means the chosen move predicted the lower reply |
| Realized reply reduction | Heuristic reply score after the equity move, minus heuristic reply score after the chosen move, from the same reconstructed position. Positive means the equity move drew the higher heuristic reply |

Held fixed: recorded EX-021 moves, ENABLE, `wespa_double`, champion defaults, no new sample, no `pair_trial_samples`, no `isolated_trial_sampling`, no depth change, no candidate or trial change.

## Population

Primary rows are EX-026 decisions with `search_to_move` true, `equity_best_selected` false, and numeric `reply_reduction`. The locked count is **37**, by game **11, 9, 8, 9** for game indexes 0, 1, 2, 3. Join key is `(game, ply)` against `EX-021_disagreement_audit_2026-10-13.json`.

The other 28 overrides are positions where the heuristic was to move. They are not primary. A heuristic reply there is not the match opponent's reply to a played search move.

Rows where either branch ends the game before a reply are `no_reply`. They are excluded, not coded as reply 0. If fewer than **30** rows remain, the run is invalid.

## Reconstruction

Replay each EX-021 game from `Game.new` with that game's seed. Apply the recorded move: `search` when `search_to_move` is true, otherwise `heuristic`. Find a play by matching `notation` over `generate_plays`. Do not call `SearchAgent.choose`. Do not draw a new opponent rack.

At each primary row, before applying the recorded move, clone the game with `to_dict` / `from_dict`. Apply the search notation and the equity notation on separate clones. If the game is not over, `HeuristicAgent.choose` on the public view of the seat to move. Reply score is `move.score` for a play and 0 for a pass or exchange.

The notation's trailing integer must equal `move.score`. More than one play with the same notation is invalid.

## Primary outcome

Spearman rank correlation between predicted and realized reply reduction on the included primary rows. Average ranks for ties. Correlation is Pearson's correlation of those ranks. Zero variance on either rank vector makes the correlation undefined.

## Secondary outcome

Spearman correlation between EX-026 `component_delta.mean_utility` and the one-ply margin gap `(chosen_score - chosen_reply) - (equity_score - equity_reply)`. Same bootstrap rule. It does not change the primary decision. Leave is outside this one-ply margin.

## Statistical method

Game-cluster bootstrap. `random.Random(20261410)`, 10000 resamples of the 4 games with replacement, pooling the included rows of the drawn games. This seed is an analysis seed. It is not a match seed and it is not 20261310.

A resample is undefined if it has fewer than 3 rows or either rank vector has zero variance. If more than 20% of resamples are undefined, the result is inconclusive. Otherwise the 95% interval is the interpolated 2.5 and 97.5 percentiles of the defined correlations: position `(n - 1) * p` on the sorted values, linear between neighbors.

Ply dependence inside a game is why the cluster is the game. A decision-level interval is not the primary interval.

## Runtime

No 40-pair match. No timing prefix of a strength sample. The 1200-second ceiling is a hard stop on this reconstruction's wall. If the wall exceeds 1200 seconds, stop and record `INVALID`. Do not drop rows or switch generators to finish under the cap.

Expected work is `generate_plays` for the recorded line plus two heuristic replies on each included position. No 6×4 trial loop.

## Decision rules

No agent is promoted. Defaults stay depth 1, `legacy`, `max_score`, floor off, flip off, both sampling flags false, `decision_trace` off.

- **MECHANISM_SUPPORTED:** included rows ≥ 30, undefined resample fraction ≤ 0.20, Spearman > 0, and the cluster interval's lower bound > 0.
- **MECHANISM_FAILED:** included rows ≥ 30, undefined resample fraction ≤ 0.20, and Spearman ≤ 0.
- **INCONCLUSIVE:** included rows ≥ 30, and either Spearman > 0 while the interval includes 0, or the undefined fraction is above 0.20, or the correlation is undefined.
- **INVALID:** replay notation mismatch, join count other than 37 or the per-game counts above, ambiguous notation, score mismatch, included rows < 30, lexicon size other than 168551, champion default mismatch, wall > 1200 seconds, or an overwritten artifact.

Support and failure are mechanism labels. Neither is a strength verdict and neither authorizes a penalty change.

## Non-goals

40-game match. Depth-2. Shared-rack sampling. Trial or candidate changes. Using EX-027 prefix spreads. Editing EX-021, EX-026, or EX-027 artifacts. Commit. Push.

## Artifacts

Do not overwrite. Inputs are read only:

- `EX-021_disagreement_audit_2026-10-13.json`
- `EX-026_decision_component_replay_2026-10-13.json`

Output, written once:

- `EX-028_reply_calibration_2026-10-14.json`
- `EX-028_reply_calibration_results.md`

Script: `scripts/ex028_reply_calibration.py`. Its sha256 is recorded in the results file after the run. A later edit that changes the measures above invalidates the run.

## Source identity at preregistration

- Branch `main`, ahead of `origin/main` by 2 (`origin/main` at `5365d37c90b3f7c6a443c2c637227797fca8c586`).
- HEAD `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643`. Working tree dirty with session 27 files. No reset, clean, stash, commit, or push.
- `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d`
- `search_sampling.py` sha256 `e568891e5cd2e55e5288ec91e06a89bb5dab09544c140a31179e02999eb4f6d1`
- `match_eval.py` sha256 `4015a80a3576395784e2926f57f511095003dee33480eb23b71ad9d9ee989202`
- `decision_trace.py` sha256 `54e5e83c7aea8f1ce83150e778b7dcc3f2d6ad73d40fb11445a000b03067277c`
- `game.py` sha256 recorded in the results file. Reconstruction uses `Game.new`, `to_dict`, and `from_dict`.
- Lexicon `lexicons/enable1.txt`. Expected `lexicon_size` 168551.
- Champion read from `SearchAgent` defaults on this tree: candidates 6, trials 4, `exact_endgame` true, `reply_eval=max_score`, `rollout_utility=legacy`, `pair_trial_samples` false, `isolated_trial_sampling` false, `rollout_depth` 1, lead floor off, equity-reply flip off, `decision_trace` false.

## Invalid-run conditions

Any condition in the decision rules. Pooling with EX-027. Treating a supported correlation as a spread gain. Changing the 30-row floor, the 20% undefined cap, the bootstrap seed, or the positive-correlation rule after seeing the coefficient.
