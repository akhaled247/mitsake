# A102 direct match-equity local development screen: preregistration

**Tree node:** A102 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A102 training/holdout outcomes. Prior routes unchanged.

## Mechanism (frozen)

Direct 3-class match-equity model on public post-reply states predicting
`(p_loss, p_tie, p_win)` jointly, valuing a candidate play by mean
`p_win + 0.5*p_tie` over common coherent public worlds after the candidate and
the opponent's simulated max-score reply. Opt-in design
`SearchAgent(a102_direct_match_equity=True)` (default `False`), active only at
`bag_count >= 20` and `opponent_rack_size > 0`, strict frozen top-six equity
support and original score-sacrifice floor preserved. Unlike VALUE-102, the
policy selection restricts candidates to **guard-feasible** support actions
(`score >= rank1.score`) before scoring, so no lower-score action can win and
be overridden by the guard. Selection uses 12 common public worlds; refills are
unknown and averaged inside each world; never the realized next rack.

## Model fit (fresh seeds)

- Training: 400 fresh randomized guarded-policy games
  `9170000001-9170000400`; at bag>=20 actor turns choose uniformly among legal
  guarded support alternatives (raw score >= floor) with logged propensities,
  deterministic static-equity below bag 20; record post-reply states with
  history>=2 and bag>=8, both actor perspectives, label terminal public outcome
  (`loss=0,tie=1,win=2`).
- Candidate 13 features: `margin/50`, `sqrt(tiles_unseen)/10`,
  `(margin/50)*(sqrt_tiles/10)`, `leave_value/20`, `max_play_score/50`,
  `board_tiles/100`, blank/S/vowels/duplicates, `last_reply_score/50`,
  `last_own_score/50`, `rack_points/50` (public + own rack only; no hidden
  rack/bag/future).
- Frozen control/ablation: same 3-class multinomial-logistic model fitted on
  the margin+bag subset (`margin/50`, `sqrt(tiles_unseen)/10`,
  `margin*sqrt_tiles/100`) only. Candidate adds the remaining public-state
  signals ("remaining score needs"). L2 `0.5*(1/N)*sum(nonbias^2)`, Newton
  fit, no hyperparameter search; weights frozen before calibration/policy
  holdout.

## Holdout Brier calibration (fresh disjoint states)

120 fresh static-equity self-play games `9170100001-9170100120`; record every
start-of-turn post-reply state with history>=2 and bag>=8 (both perspectives),
label terminal outcome. Per-game equal-weight 3-class Brier; paired game
cluster bootstrap 95% CI (20k resamples, seed `9170600001`). Gate: candidate
3-class Brier is lower than frozen margin+bag control with paired CI lower
>0 (report relative reduction, log loss, margin strata).

## Holdout within-root policy screen (fresh roots/worlds)

Fresh roots from seeds `9170200001-9170200160` (first 80 valid; static-equity
prefixes cycling plies 3,5,7,9,11,13; bag>=20, opponent rack>0, at least two
guard-feasible support plays). Native control champion seeds
`9170500001-9170500080`; same frozen 6x4 depth-1 court. Selection worlds 12
per root `9170300001 + root_index*12 + w`; evaluation worlds 16 disjoint per
root `9170400001 + root_index*16 + w`, all six support actions evaluated to
settlement under frozen static-equity continuation. Compare candidate
conversion policy vs margin+bag baseline policy on same selection worlds,
mean-post-reply-margin ablation, and native champion. Gate: candidate
evaluation MP exceeds margin+bag baseline and native champion in mean, and
paired root-cluster bootstrap 95% CI for candidate minus margin+bag baseline
is lower >0. Report all deltas, regret, ranking accuracy, switches, guard
overrides and timing.

## Parity and clocks (if policy screen passes)

Add opt-in default-off `SearchAgent(a102_direct_match_equity=True)` with
validation restricted to the champion depth-1 court; preserve native path
when off (RNG/action parity), preserve guard, determinism, and deadline
fallback. Fresh focused tests; matched-clock static-opponent games with 5s
cap/250ms reserve verify zero hard overruns and record timing. No external
panel/default change/official seeds/strength claim.

Fresh seed bands exact-boundary checked before prereg:
train `9170000001-9170000400`; calibration `9170100001-9170100120`; roots
`9170200001-9170200160`; selection worlds `9170300001-9170300960`;
evaluation worlds `9170400001-9170401280`; native seeds
`9170500001-9170500080`; bootstrap `9170600001`.
