# EX-034 — Offline diagnosis of stored EX-033 overrides

Status: **preregistered** before any EX-034 summary is computed. No new games. No trajectory replay. No champion change.

## Source

Primary rows from `EX-033_stage_margin_main_2026-10-14.json`: `status=ok`, `exact_used=false`, margin present. Pilot rows and held-out seeds are not used. Held-out positions were never stored, and this id will not generate them.

The 233 positions sit in 10 games. Every interval below resamples games, not positions. Bootstrap: 2000 draws, seed `20261631`, interpolated percentiles 0.025 and 0.975. Leave-one-game-out is reported and is not an independent confirmation.

## Step 1 — Agreement and concentration

- Agreement: stored notations are equal.
- Disagreement: `override` is true.
- Agreement rate: mean of the agreement indicator, game-cluster interval.
- Disagreement margin: same one-ply margin as EX-033, restricted to disagreements. Mean, median, percentiles, game-cluster interval, leave-one-game-out.

Negative mass is the sum of disagreement margins that are below 0. Let `k = max(1, ceil(0.10 * n_negative))`. The position share is the sum of the `k` most negative margins divided by the negative mass. The game share is the most negative game's negative mass divided by the total negative mass.

`CONCENTRATED` if the position share is at least 0.50. Otherwise `SPREAD`. The game share uses the same 0.50 bar and is reported separately. This describes the stored sample. It does not change the champion.

## Step 2 — Components, not causes

Stored for both moves: immediate score, leave, exposure. `search_predicted_mean_reply` exists only for the move search selected. The heuristic move's predicted reply was not stored. The paired predicted-reply comparison is **unavailable**. Realized reply scores are outcome pieces, not the search prediction.

For each disagreement, with S minus H:

- `score_delta`
- `leave_delta` when both leaves are present
- `exposure_delta` = search exposure minus heuristic exposure

Contributions to S relative to H, using the equity signs already in the engine (`score + leave - exposure`):

- score contribution = `score_delta`
- leave contribution = `leave_delta`
- exposure contribution = `-exposure_delta`

The descriptive favoring term is the largest of those three. A tie goes to score, then leave, then exposure. If every contribution is missing or none is strictly positive, the label is `STORED_TERMS_OPPOSE`. That label means the stored terms do not favor S. It does not mean the reply term caused the override.

Groups are counted. Mean margin inside a group is descriptive. Group intervals are not decision claims. No group is called a cause.

## Step 3 — One exploratory rule, or none

A modified rule is computed only if both of these are true on disagreements with margin below 0:

- the fraction with `search_score < heuristic_score` is at least 0.60
- the game-cluster interval for that fraction lies entirely above 0.50

If either fails, the result is `NO_RULE`. No other rule is tried.

If both pass, the only rule is: keep the heuristic move when search's immediate score is strictly lower; otherwise keep the stored search move. On a rejected override the policy margin is 0. On an accepted override it is the stored margin. Agreements stay 0. The game-cluster mean of that policy margin is exploratory because the rule was selected on these same 10 games. It is not a confirmation, not a strength result, and not a champion change.

## Out of scope

New trajectories, held-out games, match play, candidate count, trial count, sampling flags, and any default change.
