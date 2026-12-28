# RENEW weak-keep duration pricing: preregistration

**Tree node:** RENEW (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. Frozen before predictor
training/census outcomes. Prior closed routes unchanged.

## Predictor (frozen before census)

Fresh independent predictor games: 512 static-equity self-play games seeds
`9141000001-9141000512` (both seats deterministic `static_equity_continuation`).
At each own turn record legal maximum immediate score (`native_max_play_score`)
and the leave-letter multiset after the actual policy play. Retained-letter
features are type multiplicities only (27 letter counts including `?`,
divided by 7), plus public decision-time `bag_count/50`, `board_tile_count/100`,
and actor `margin/50` (30 features total; no private tile identities, words,
hidden racks, or future features). Unit of rows = player turn with at least two subsequent own turns in that
game (Amendment 01, before census: all turns rather than bag>=25 only,
because restricting predictor fitting to bag>=25 made the two-step event
extremely rare and left predicted probabilities nearly degenerate; census
roots remain bag>=25).

Fit two ridge-logistic (L2 alpha=1.0, no hyperparameter search, Newton fit)
models:
- **two-step duration predictor** `p_two`: probability that the next **two**
  consecutive own legal maxima are both `<20`;
- **one-step risk predictor** `p_one`: probability that the next own legal
  maximum is `<20` (same features/label source).
Predicted clearance score is `p_two` (higher = longer predicted weak-keep
duration). Models are frozen before census; cross-fitting is not needed for
the predictor because census/evaluation games are fresh and independent.

## Natural 512-game census

Fresh local nonofficial natural champion self-play games
`9140000001-9140000512`, same frozen 6×4 depth-1 legacy-equity court and
deterministic seat seeds `game_seed*10+seat`. Preselect actor seat uniform
`{0,1}` and 1-based own turn uniform `{2,3,4,5,6,7}` using stream
`9140009001+game_index`; play to that actor turn. Keep unreached or
`bag_count < 25` as zero opportunity (reported).

At an eligible root with `bag_count >= 25`: frozen support six, static rank-one
score floor, guard-feasible actions = plays with `score >= floor`. For each
eligible action compute retained-leave type counts, `p_two`, `p_one`, static
equity (existing KLV2 equity), placements/draw count, and immediate leave KLV.
A qualifying pair consists of two guard-feasible support actions with
`|static_equity_a - static_equity_b| <= 3.0` points and
`|p_two_a - p_two_b| >= 0.001` predicted clearance difference (Amendment 01,
before census: the predictor training two-step base rate was ~0.3%, so a
0.02 absolute probability threshold exceeded the observed scale; 0.001 is
the frozen minimum non-degenerate difference); choose the
qualifying pair with largest `|p_two_a - p_two_b|` (ties smaller equity gap,
then support order). `high` = larger `p_two`, `low` = smaller `p_two`.
Census reports pair prevalence over all 512 natural games, qualifying-pair
gap distributions, multiplicity features, and realized future stalls only as
descriptive audit (never used for pair selection).

Census trigger: qualifying pairs in **>=10% of all 512 natural games**
(`>=52`). If fewer, stop and close RENEW without held-out evaluation.

## Held-out three-pair evaluation (only if census trigger passes)

For each targeted census root (action indices frozen before evaluation), use
16 fresh common coherent public evaluation worlds per root
`9140200001 + game_index*16 + w`, disjoint from predictor/census games. Apply
the fixed `high` and `low` root actions to the same world, then play three
own-reply pairs (round 1 root action + opponent reply, round 2 own play +
opponent reply, round 3 own play + opponent reply) under two fixed
continuation policies controlling both seats after the root action:
- **P1 `static_equity`:** deterministic `static_equity_continuation` both seats.
- **P2 `reply_aware_guard1`:** guarded native depth-1 SearchAgent
  (`candidates=6, trials=1, rollout_depth=1, exact_endgame=False,
  candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
  reject_score_sacrifice_override=True, total_decision_deadline_ms=1000,
  reserve=50, cooperative movegen=True`) with deterministic per-world seat
  seeds.
All moves are legal public-information seats; actual settlement is included
in score changes when the game ends; if the game ends before three pairs,
remaining own/opponent scores are zero and final own leave potential is zero
(actual settlement only, zero terminal potential).

For a complete pair trajectory let `s_i` = actor points on its own play in
round `i` and `o_i` = opponent reply points in round `i`; `L_1` = root action
leave KLV and `L_i` = actor leave KLV after own play in round `i`.
**Primary rounds-two-and-three residual**:
`resid = (s_2 - o_2 + s_3 - o_3) + (L_3 - L_1)` = sum of rounds 2–3 round
rewards `(s_i - o_i)` plus successive leave changes `L_i - L_{i-1}` with
`L_1` the root leave KLV (telescoping identity verified exactly on every
complete trajectory). Also report the literal full-net residual
`(s1-o1+s2-o2+s3-o3) - s1 - L1 + L3 = resid - o1`. If the game ends early,
completed rewards are used with zero missing terminal potential. Root score
and root KLV are treated as paid by the immediate root choice; higher
predicted duration is predicted to have **lower** residual.

Per targeted root and policy, average residual high/low over its 16 worlds;
primary paired gap is `gap = resid_low - resid_high` (positive in predicted
direction). Paired root-cluster bootstrap 95% CI (20,000 resamples, seed
`9140999001`). Separation beyond one-step risk is tested by OLS of per-root
`gap` on `[1, delta_p_two, delta_p_one, delta_equity, delta_draw_count]`
where `delta_p_two = p_two_high - p_two_low > 0` and similarly for one-step
risk/equity/draw; duration coefficient must be positive (predicting positive
gap) with bootstrap 95% lower bound >0. Immediate net (static equity within 3
points) and draw count are included as matched covariates; report the exact
matched subset (`|delta_equity| <= 1` and `delta_draw_count == 0`) separately.

## Decision gate (frozen)

Advance duration pricing only if all hold:
1. census qualifying pairs in `>=52/512` natural games;
2. primary mean paired `gap = resid_low - resid_high >= +1.0` point per
   targeted root with root-cluster 95% CI lower bound `>0` under **both** P1
   and P2;
3. duration coefficients in the covariate-adjusted OLS above are positive
   with bootstrap 95% lower bound `>0` under both P1 and P2 (separation beyond
   one-step risk predictor);
4. all targeted roots complete with zero terminal-path errors, no hidden
   information in selection, and no post-hoc threshold changes.
Reverse, null, or one-step-explained effect closes duration pricing. No
retuning, seed expansion, online predictor, default change, or external panel.
Seed bands: predictor games `9141000001-9141000512`; census games
`9140000001-9140000512`; preselection `9140009001`; evaluation worlds
`9140200001-9140208192`; bootstrap `9140999001`.
