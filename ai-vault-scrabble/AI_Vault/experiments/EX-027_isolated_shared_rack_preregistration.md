# EX-027 — Isolated shared-rack sampling vs independent samples

Status: **preregistered** before any EX-027 game, prefix, or profile timing run.

Written after code inspection. No match output existed for this id when this file was saved.

## Expectation

I expect isolated shared-rack assignment to raise paired mean spread versus `HeuristicAgent` by at least 8 points over independent isolated samples, with the 95% interval's lower bound above 0. I abandon promotion if that bar is missed, if any game hits the turn limit, or if combined match wall exceeds 1200 seconds.

## Relation to earlier ids

EX-015 toggled `pair_trial_samples` on `SearchAgent.rng`. That reshuffled later draws. EX-016 ran this same isolated factor on seed base **20261010** and did not clear +8 (paired mean −2.25). That run also exceeded its own 700-second ceiling, so it is not a valid strength verdict and it is not pooled here. EX-026 showed that sharing racks changes rankings on the EX-021 sample (override rate 0.596 to 0.413). That is a mechanism finding, not a spread result. EX-027 tests spread on a new seed. It does not retune trials, candidates, depth, utility, or reply policy.

## Hypothesis

**HY-028.** With decision-local sampling on both arms, one opponent-rack sample per trial index shared by every root candidate improves match spread against `HeuristicAgent` relative to an independent sample for each candidate and trial.

## Mechanism

Per rollout decision, `decision_seed = decision_sampling_seed(search_seed, decision_index)` in `search_sampling.py`. The draw uses `random.Random` on that seed. It does not read `SearchAgent.rng` or `Game.rng`.

- **Control:** `independent_candidate_trial_rack` for each `(stable_candidate_id, trial_index)`.
- **Treatment:** `paired_trial_racks`, one rack per trial index, reused for every candidate.

`rollout_utility` stays `legacy` (`score − reply_score + leave`). Reply stays `max_score`. Depth stays 1. The equity-lead floor stays off. The equity-reply flip stays off. Exact endgame stays on at the current tile cap. `decision_trace` stays off during timed games, so override rate and immediate-score sacrifice are not match endpoints. Those quantities remain the EX-026 measurements.

## One factor

| Arm | `isolated_trial_sampling` | `pair_trial_samples` |
| --- | --- | --- |
| Control | true | false |
| Treatment | true | true |

Held fixed: `rollout_utility=legacy`, `reply_eval=max_score`, `rollout_depth=1`, candidates 6, trials 4, `exact_endgame=true`, lead floor off, equity-reply flip off, ENABLE, `wespa_double`, fresh agents per game. Champion defaults stay false for both flags. No second mechanism is added. The flags already exist (`SearchAgent.choose`, `match_eval._make_side`).

## Evaluation

`HeuristicAgent` as agent B. Search is agent A. Same seating as EX-014 through EX-016.

## Seed

Seed base **20261310**, chosen before any EX-027 game. Not 20261010 (EX-016), 20261011, 20261050, 20261110, 20261120, 20261130, 20261150, 20261160, 20261210, 20261211, 20261220, 20261221, 20261250, or 20261260.

Game `i` uses `game_seed = 20261310 + i`. `pairing_key` is that seed. Agent A starts on even `i` (20 of 40). The opponent search seat, when search is not on the left, uses `game_seed + 10000` (`match_eval.play_series_recorded`). Both arms use the same seeds and the same start bits. A new `SearchAgent` is built for each seat of each game.

## Primary outcome

Paired mean of `spread_a(treatment) − spread_a(control)` on equal `pairing_key`. Positive favors treatment.

## Secondary outcomes

W–D–L, score rate, count of pairs with Δ ≠ 0, per-arm mean spread, per-arm wall, combined wall, wall ratio (treatment / control), truncations. Override rate and immediate-score sacrifice are **not** collected: `decision_trace` stays off. They are not adoption criteria.

## Confidence interval

Sample standard deviation of the 40 paired differences with divisor `n − 1`. Standard error is that deviation divided by `sqrt(n)`. The 95% interval is mean ± 1.96 × SE. This is the normal approximation in `benchmark.summarize`, applied to the paired differences. Games are paired by seed and starting seat only. Lines diverge after the first different move.

No win-count gate. EX-016's adoption rule for this factor had none. EX-022's current +8 rule has none. W–D–L stays secondary.

## Runtime estimator and prefix

Documented estimator, same as EX-020: `point = 10 × (control_4_wall + treatment_4_wall)`.

Wall is `total_wall_seconds` from `match_eval` (sum of per-game `wall_seconds`). Process startup is outside that sum. Both prefix processes are cold starts. The profile script's measured wall is `SearchStats.wall_seconds` inside `choose`, after one untimed `generate_plays` warmup in that process. Startup is not inside the three-position sum. Control and treatment profiles are separate processes. Backend is `SCRABBLE_NATIVE=1` or unset. The profile calls `SearchAgent` with the same defaults `match_eval` uses for utility, reply, depth, exact endgame, candidates, and trials. It is a single decision on three fixtures, not a match. The prefix is the match configuration.

Variance rule, fixed before timings: let CV be the sample coefficient of variation (`s / mean`, divisor `n − 1`) of the eight prefix per-game wall times. If CV > 0.15, `conservative = point × (1 + CV)`. Otherwise `conservative = point`.

**Hard stop:** if `conservative > 1200`, do not start the 40-pair match. The prefix is not a strength result.

Prefix: 4 games, seed base 20261310, both arms, native. Those four seeds are also the first four match pairs if the match runs. Their prefix spreads are not analyzed.

## Adoption

Promote shared-rack assignment to the champion only if all of the following hold:

1. All 40 pairs complete.
2. `truncated_games = 0` on both arms.
3. Paired mean ≥ **+8**.
4. 95% CI lower bound **> 0**.
5. Combined `total_wall_seconds` ≤ **1200**.
6. `python -m pytest -q --tb=line` and `SCRABBLE_NATIVE=1 python -m pytest --tb=line --override-ini addopts= -q` both exit 0.

Otherwise the champion stays `pair_trial_samples=false`, `isolated_trial_sampling=false`. A miss does not authorize another seed.

EX-016 also required wall ratio ≤ 1.05 and a 700-second ceiling. Those belonged to that finished id. This id uses the later project ceiling of 1200 seconds (EX-019 onward and the EX-027 directive). Wall ratio is secondary. That is a stated deviation, chosen before data, not a change after seeing EX-027 spreads.

## Profile artifacts

Same fixtures as EX-016 (`opening_seed7`, `after_one_greedy_opening`, `empty_bag_8_rack_tiles`), 6×4:

- `profile_EX-027_isolated_control_2026-10-14_python.json`
- `profile_EX-027_isolated_control_2026-10-14_native.json`
- `profile_EX-027_isolated_treatment_2026-10-14_python.json`
- `profile_EX-027_isolated_treatment_2026-10-14_native.json`

Check `opponent_reply_generations` (24 on a rollout fixture that is not exact) and `sample_draws` (24 control, 4 treatment) before the prefix.

## Match artifacts

Do not overwrite. `--overwrite` is not used.

- Prefix: `EX-027_prefix_isolated_{control,treatment}_2026-10-14.json`
- Match, only if the prefix gate passes: `EX-027_search_vs_heuristic_isolated_{control,treatment}_2026-10-14.json`

## Source identity at preregistration

- Branch `main`, ahead of `origin/main` by 2.
- HEAD `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643`. The earlier note of `7991c7a` and a dirty tree is stale: EX-026 is inside this commit and the tree was clean before these EX-027 files.
- `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d`
- `search_sampling.py` sha256 `e568891e5cd2e55e5288ec91e06a89bb5dab09544c140a31179e02999eb4f6d1`
- `match_eval.py` sha256 `4015a80a3576395784e2926f57f511095003dee33480eb23b71ad9d9ee989202`
- `decision_trace.py` sha256 `54e5e83c7aea8f1ce83150e778b7dcc3f2d6ad73d40fb11445a000b03067277c`
- `scripts/profile_search_three_positions.py` sha256 `bef6b7cc6ca659a6ee308991b1ca743f5ed5595bebb2f932f551737bfeea4013`
- Lexicon `lexicons/enable1.txt`. Expected `lexicon_size` 168551. A different count invalidates the run.
- Primary backend: native (`SCRABBLE_NATIVE=1`). If that import fails, stop. Do not switch to Python for the match.

## Invalid-run conditions

Hash or flag mismatch against this file. Isolated sampling off on either arm. Any turn-limit truncation. Combined match wall > 1200. Incomplete pairs. Pytest failure. Overwrite of an existing artifact. Silent backend or budget change. Using prefix spreads as evidence. Pooling with EX-016 or EX-015. A prefix `conservative` above 1200 is a gate failure: no match and no strength claim.
