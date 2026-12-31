# RENEW-TURN finite-pool draw-slot surplus: preregistration

**Tree node:** RENEW-TURN (parent RENEW), exclusive experiment-tree queue.
**Stage:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. Frozen before RENEW-TURN
label generation or holdout outcomes. Not conditional on RENEW persistence
(the gate here is a distinct supply-interaction test).

## Frozen first-turn recovery forecast

Reuse the frozen one-step predictor from
`RENEW_DURATION_PREDICTOR_2026-12-28.json` (trained on fresh independent
`9141000001-9141000512` games; no refitting here) to compute `p_one` for each
candidate's retained-leave letter multiplicities + public decision features.

## Natural root/pair cohort (fresh seeds)

Generate fresh local nonofficial static-equity self-play prefixes (both seats
deterministic `static_equity_continuation`) from:
- training game seeds `9160000001-9160004096` (4096 games);
- holdout game seeds `9161000001-9161004096` (4096 games).

Per game preselect actor seat uniform `{0,1}` and 1-based own turn uniform
`{4,5,6,7,8,9,10}` using deterministic per-game stream
`9169000001+game_index` (train) / `9169005001+game_index` (holdout), play only
to that turn. Keep unreached or `bag_count` outside `[20,50]` as zero
opportunity.

At an eligible root: frozen six-candidate equity support, rank-one score
floor, guard-feasible plays (`score >= floor`). A qualifying pair consists of
two feasible plays differing by **at least 2 tiles played** (longer vs
shorter), static-equity difference `<= 3.0` points, and comparable frozen
first-turn recovery forecast `|p_one_long - p_one_short| <= 0.10`. Choose one
pair per root: largest tile-count difference, then smallest equity gap, then
smallest p_one gap, then support order (longer defined by placements). Log
pair counts, equity/spend differences, supplies, and actions by indices only
(no words or hidden tiles).

## Public pair features (locked before outcomes)

All features are computed from the root public view and actor's own rack at
decision time (no realized draws):
- `d_extra = placements_long - placements_short >= 2`;
- `d_klv = leave_value_KLV(long_leave) - leave_value_KLV(short_leave)`;
- `d_equity = static_equity(long) - static_equity(short)`;
- `supply_quality = sum_{letter in public unseen} count(letter) *
  TILE_LEAVE[letter] / total_unseen` (existing heuristic tile-leave table;
  `?` = 18.0; public unseen = bag + opponent rack multiset);
- `finite_pool_marginal = d_extra * supply_quality *
  (1 - d_extra / (total_unseen + 1))` (diminishing marginal draw surplus from
  the shared finite pool).

## Training (independent expected conversion prices)

For each training pair, evaluate the two fixed root actions on **8 common
coherent public worlds** (`9162000001 + game_index*8 + w`, w=0..7) under
`static_equity_continuation` to WESPA-double settlement; label
`D = mean_spread(long) - mean_spread(short)`. No realized next-rack/bag feature
is used in the features. Fit three frozen OLS models with intercept:
- **constant turnover baseline:** `[1, d_extra, d_klv, d_equity]`;
- **finite-pool marginal candidate:** `[1, d_extra, finite_pool_marginal,
  d_klv, d_equity]`;
- **shuffled feature placebo:** same candidate design with
  `finite_pool_marginal` values permuted across training pairs using
  deterministic seed `9169009001` before fitting.
Lock coefficients and training median `supply_quality` threshold before
holdout. Expected candidate coefficient on `finite_pool_marginal` is positive
(more favorable unseen supply makes extra draw slots worth more), and supply
strata are frozen: favorable `>= train median`, poor `< train median`.

## Holdout evaluation (fresh games/worlds)

For each holdout pair root, predict paired difference `D_hat` under each
policy; select longer if `D_hat > 0`, otherwise shorter (ties shorter):
constant baseline, finite-pool candidate, and shuffled placebo (using
holdout `finite_pool_marginal` values permuted with independent deterministic
seed `9169009002`). Evaluate both fixed actions on 16 fresh common coherent
public worlds per pair root under two continuations:
- **C1 `static_equity`:** `static_equity_continuation` both seats to
  settlement (`finish_terminal_world`; seeds `9166000001 + game_index*16 + w`).
- **C2 `reply_aware_guard1`:** guarded native depth-1 SearchAgent
  (`candidates=6, trials=1, rollout_depth=1, exact_endgame=False,
  candidate_pool="equity", reply_eval="max_score",
  rollout_utility="legacy", reject_score_sacrifice_override=True, 1000 ms
  cap/50 ms reserve, cooperative movegen`) deterministic per-world seat seeds,
  same 16 worlds.

For each root/policy/continuation record selected action, mean terminal actor
spread, actor final score, and opponent final score. Paired metrics:
- candidate policy minus constant baseline policy per pair root (C1 primary,
  C2 sensitivity); candidate minus shuffled placebo; shuffled placebo minus
  constant; and both-actions observational long-minus-short.
- Paired root-cluster bootstrap 95% CI (20,000 resamples, seed `9169990001`).
- On holdout pairs, observed supply interaction = mean `long-minus-short`
  terminal spread in frozen favorable stratum minus poor stratum, with paired
  bootstrap 95% CI; sign-correct requires candidate coefficient >0 and
  favorable-minus-poor interaction >= +1.0 point with lower bound >0.
- Report own-score and opponent-score components (reject feature merely
  predicting larger own scores with equal opposing gains; net spread gate
  must hold).

## Decision gate (frozen)

Advance only if all hold:
1. finite-pool training coefficient on `finite_pool_marginal` > 0;
2. holdout favorable-minus-poor observational long-minus-short interaction
   `>= +1.0` point with paired 95% CI lower >0 and sign matching positive
   coefficient;
3. C1 primary paired candidate policy minus **constant turnover** baseline
   `>0` with 95% CI lower >0;
4. C1 primary paired candidate policy minus **shuffled feature placebo**
   `>0` with 95% CI lower >0 (permutation does not retain the gain);
5. all holdout pair roots/worlds complete, zero illegal/floor breaches, no
   hidden data in selection. Report C2 sensitivity and weighted all-natural-game
   net (zero for non-pair games). Failure closes RENEW-TURN without retuning,
   expansion, online enumeration, or panel.
Seed bands exact-boundary checked before prereg; no official blocks, default
change, or strength claim.
