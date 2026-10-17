# EX-031 — Stage-dependent one-ply margin of search

Status: **STOPPED_AT_RUNTIME_GATE** (D-031). The text below is the pre-measurement registration. Thresholds were not edited after the pilot. No champion change is authorized.

## Git and champion at registration

- Branch `main`, HEAD `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643`, ahead of `origin/main` by 2.
- Tree **dirty** with sessions 27–29 (EX-027 through EX-030). Those files stay. This experiment does not reset, clean, or overwrite them.
- Champion `champion-legacy-depth1`, from `CHAMPION_REGISTRY.md` and `SearchAgent` defaults in code: `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, `equity_lead_floor=None`, `equity_reply_flip=False`, `decision_trace=False`, candidates 6, trials 4.
- Lexicon: `lexicons/enable1.txt` (ENABLE). Not CSW24. No WESPA/CSW24 strength claim.
- Measurement backend: `SCRABBLE_NATIVE=1` (opt-in, D-011). Python remains the champion default install.
- Prior seeds not reused for these games: `20261010`, `20261011`, `20261050`, `20261110`, `20261120`, `20261130`, `20261150`, `20261160`, `20261210`–`20261260`, `20261310`. `20261410` is the EX-028 bootstrap seed and is not a game seed here.

## Question and hypothesis

**HY-032.** Additional champion search has a position-dependent one-ply benefit. The benefit may be weak early and stronger later. This file does not assume that pattern.

The experiment may conclude benefit in one or more stages, harm, no demonstrated stage pattern, or an inconclusive result.

## Policies

Both policies see the same `PublicView` (acting rack, unseen multiset, bag count, scores). Neither receives the opponent's rack as a separate input.

- **Policy H:** `HeuristicAgent.choose`. Equity-best legal play. Exchange fallback when no play exists.
- **Policy S:** a new `SearchAgent` per position with champion settings listed above, plus `decision_trace=True` only so the selected candidate's mean sampled reply can be recorded. `decision_trace` must not change the move relative to `decision_trace=False` (Gate A parity test). Analysis seed is `game_seed * 1009 + ply`. That seed is per position. It is not `isolated_trial_sampling`, and it is not the trajectory agent's RNG.
- **Override:** Policy S notation differs from Policy H, and Policy S did not take the exact-solver return. An exact-solver choice that differs is `exact_disagrees`, not an override.
- Exact eligibility follows `public_view_exact_eligible` (empty bag, combined racks ≤ 6). When Policy S uses that solver, the row is diagnostic only. Approximate search is not a replacement for it, and this run does not add a second approximate-search pass on those positions.

## Trajectory

Games are champion `SearchAgent(seed=game_seed)` versus `HeuristicAgent`, `endgame_mode=wespa_double`, alternate who starts (`index % 2 == 0` means search starts). The trajectory agent plays its own seat. Later positions are therefore champion-versus-heuristic positions, not a disagreement-only slice. Analysis policies are recomputed on the snapshot and are not what continues the game, except when the trajectory seat happens to match one of them.

## Primary endpoint

Independence: the margin does **not** use legacy utility `score − sampled max-score reply + leave`. The follow-up is `HeuristicAgent` on the true opponent rack (that player sees their own rack). Leave and exposure are recorded and are not in the margin. EX-028 found the sampled reply penalty was not calibrated to this reply, which is why the search objective is not the endpoint.

For acting player P, `spread = score[P] − score[1−P]`.

`delta(move)` is the spread after `Game.apply(move)` minus the spread before it. If the game is not over, `HeuristicAgent` then replies and that reply is applied before the after-spread is read. A root move that ends the game includes terminal settlement and has no reply.

`margin = delta(S) − delta(H)`.

Positive means Policy S raised P's score differential more than Policy H under that one-ply follow-up.

Agreements stay in the mean. Their margin is the computed difference, which is 0 when both moves are the same transition.

This is a diagnostic proxy. It is not match equity and not a win-rate claim.

## Population

Primary rows: `status=ok` and `exact_used=false`. Exact-solver rows are excluded from the primary mean and from stage means.

Invalid or errored evaluations are counted and dropped. They are not imputed. Positions already stored from a game that later hits `turn_limit` stay in the primary set if their own evaluation succeeded. `turn_limit` is not a finished match.

## Stages

Bag size is not the whole position. Rows also store ply, both rack sizes, score difference, and the features below.

| Stage | Bag tiles | Note |
| --- | --- | --- |
| `opening` | ≥ 81 | Added before measurement. A new game deals 14 tiles, so the bag starts at 86. The requested early bin starts at 50. |
| `early` | 50–80 | Requested bin |
| `middle` | 25–49 | Requested bin |
| `late` | 1–24 | Requested bin |
| `bag_empty` | 0 | Approximate-search rows only |

EX-026 `bag_phase` (60 / 20) is a different locked binning and is not used here.

A stage is **adequate** only if it has at least 8 distinct games and 20 primary positions. Otherwise the stage label is `UNDERPOWERED`.

## Sample

| Role | Seeds | Games | Used for the decision |
| --- | --- | --- | --- |
| Pilot | `20261431`, `20261432` (indices 0–1) | 2 | No. Cost, replay, endpoint errors only |
| Main | `20261433`–`20261448` (indices 2–17) | 16 | Yes |
| Bootstrap | `20261432` | 2000 resamples | Interval only. Not a game seed. The number 20261432 is also pilot game index 1's game seed. The bootstrap RNG is separate. |
| Held-out, not run | `20261480`–`20261495` | 16 | Reserved for a later confirmation. No threshold is fit on the main sample |

Game seed = `20261431 + index`.

## Statistics

Clustering unit is the game, not the position.

Primary statistic: position-pooled mean margin. 95% interval: resample games with replacement, pool their primary rows, take the mean, 2000 draws, seed `20261432`, interpolated percentiles 0.025 and 0.975 (same percentile helper shape as EX-028). If fewer than 2 games have primary rows, or the undefined fraction of draws exceeds 0.05, the interval is null.

Also report the position median, percentiles 10/25/75/90, override rate, and per-stage position and game counts. These do not change the labels.

Leave-one-game-out: recompute the mean without each game. If a `BENEFIT` or `HARM` label would apply and any leave-one-out mean has the opposite sign from the full mean, the label becomes `INCONCLUSIVE` (`sensitive_to_one_game`).

Stage differences, only when both stages are adequate: late−early, middle−early, bag_empty−early, opening−early, using the same game resample. `POSITIVE` if the interval lies above 0, `NEGATIVE` if it lies below 0. A draw with no rows in one stage is undefined.

## Labels (locked)

Overall and each adequate stage:

- `BENEFIT`: interval entirely above 0, and the minimum sample is met, and leave-one-out does not flip the sign.
- `HARM`: interval entirely below 0, same conditions.
- `INCONCLUSIVE`: interval includes 0, interval missing, sample short, or sign-flip sensitivity.
- Stage only: `UNDERPOWERED` when the stage minimum is missed. No benefit or harm claim on that stage.

Overall minimum: 30 primary positions and 8 games. Stage minimum: 20 and 8.

Pattern:

- `STAGE_DEPENDENT` if any listed difference is `POSITIVE` or `NEGATIVE`.
- `SINGLE_STAGE_SIGNAL` if at least one adequate stage is `BENEFIT` or `HARM` and no listed difference excludes 0.
- `NO_STAGE_EFFECT` if at least two stages are adequate and none of those is `BENEFIT` or `HARM` and no difference excludes 0.
- Otherwise `INCONCLUSIVE`.

Experiment result, which is not an adoption:

- `STOPPED_AT_RUNTIME_GATE` if the runtime rule stops the main sample.
- Else `STAGE_DEPENDENT`, `SINGLE_STAGE_SIGNAL`, `OVERALL_ONLY` (overall `BENEFIT` without a stage-difference signal), `HARM` (overall `HARM` without `STAGE_DEPENDENT`), `NO_STAGE_EFFECT`, or `INCONCLUSIVE`.

Practical bar for question 5 only: mean primary margin ≥ 1.0 and overall `BENEFIT`. That bar does not promote the champion. A smaller positive mean is not treated as enough to justify default-on search.

## Exploratory (not labels)

Recorded, then summarized, and ignored by `classify`: equity gap split at 2.0, score-difference sign, bingo available, empty triple-word count zero versus not, search reply standard deviation when the trace has reply scores. No cut is chosen after looking at margins.

## Features recorded when the engine already has them

Game index, seed, ply, player, bag count, both rack sizes, score difference, legal play count, top two equities and the gap, both notations, override flag, exact flags, immediate score, leave, exposure, bingo flags, empty TW count, open-anchor count, search mean sampled reply and its trial spread, reply-generation count, simulations, trials, root-generation seconds, search wall seconds, one-ply seconds, fingerprint, trajectory notation, backend.

Unavailable and left null rather than invented: a second approximate search on exact-solved positions, opponent-reply uncertainty beyond the four trial replies, win rate, full-game equity.

## Runtime

Planning estimate, before timing: EX-027's native 4-game search-versus-heuristic prefix was 37.16 s with search on one seat. This design searches every snapshot plus the trajectory seat, about three times that search load: about 28 s per game. Pilot about 56 s. Main 16 games about 448 s. ×1.5 safety about 672 s. Pilot plus main about 730 s. Ceiling 1200 s.

Gate B: after the pilot, `projected = (pilot_wall / 2) * 16 * 1.5`. If `projected + pilot_wall > 1200`, do not start the main sample.

During the main loop, if measured pilot wall plus main wall already exceeds 1200 s, stop. Partial main rows are not a success sample. Disposition `STOPPED_AT_RUNTIME_GATE`.

Replay check: rebuild each pilot game with the trajectory agents only and match fingerprints. Repeat for main index 2. A mismatch stops the run as `INVALID`.

## Confirmation

A later experiment may use held-out seeds `20261480`–`20261495`. It needs its own preregistration. Fitting a bag-size or equity-gap threshold on this main sample is not allowed. No adaptive policy is enabled here.

## Out of scope

Champion defaults, candidate count, trial count, sampling flags, reply objective, rollout utility, lead floor, equity-reply flip, 40-game strength match, seeds listed above, CSW24 data, commits, pushes.
