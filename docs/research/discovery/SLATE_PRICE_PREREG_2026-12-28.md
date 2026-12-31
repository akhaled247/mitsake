# SLATE-PRICE better fallback after veto: preregistration

**Tree node:** SLATE-PRICE (parent SLATE), exclusive experiment-tree queue.
**Stage:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. Frozen before SLATE-PRICE
data generation or outcomes. Original six-candidate support and rank-one score
floor are held fixed; no support expansion is stacked (SLATE support ceiling
unchanged).

## Question and intervention (frozen)

At `bag_count >= 20`, use the frozen champion guarded Rust 6x4 depth-1
legacy-equity court in natural self-play. A root is **vetoed** when the raw
rollout winner (maximum trial mean over the original six support actions,
first-rank tie) has raw score below the static rank-one floor
`support[0].score`. The current guard fallback is static rank one
(`support[0]`). We test whether a deterministic second fallback chosen before
trials by lowest predicted opponent legal-reply exposure recovers value only
when the guard fires, without changing the floor or support.

**Treatment fallback (only if veto fired):** among original support plays
with `score >= floor` and static `equity >= equity(rank1) - 2.0` (within two
static points of rank one), select the action with lowest **cross-fitted
predicted opponent legal-reply exposure**; ties keep earlier static rank.
No action below floor is ever selected. On non-veto roots all policies retain
the incumbent champion action unchanged.

**Cross-fitted public score forecasts (frozen):**
- K=5 folds by `game_index % 5`, split by root; fit on the other folds.
- For each training root and each feasible support play (score >= floor),
  obtain target expected opponent max immediate reply score by averaging over
  **4 common coherent public label worlds** sampled from that root's public
  unseen (`make_public_world`, label-world seeds below). Apply the play, then
  score the simulated opponent rack's max legal play on the resulting public
  board with native max-score movegen (average points; no hidden real rack or
  bag is used). These label worlds are disjoint from evaluation worlds.
- Feature vector (actor-local public/own rack only, 12 fixed features):
  `score/50`, `leave_value(KLV2)/20`, `placements/7`, bingo flag
  (`score>=50 or placements==7`), existing geometric exposure penalty/10,
  blank kept, S kept, vowels/7, leave points/30, duplicates/2,
  main-word length/7, words count/3.
- Ridge regression with fixed intercept (unpenalized intercept; L2 alpha=1.0
  on slopes), no hyperparameter search, solved in closed form per fold.
  Each held-out root uses the model fitted without its fold; out-of-fold
  predictions rank its within-two feasible fallbacks. No online reply
  generation is added to the decision.

**Controls:**
- `rank_one`: current guard fallback (static rank one) whenever vetoed;
  champion action otherwise.
- `tie_order_placebo`: whenever vetoed, second feasible action in original
  static-equity support order within two static points of rank one (rank one
  if none); champion action otherwise.
- `constrained_rollout`: whenever vetoed, feasible support action with maximum
  observed rollout trial mean on the original champion trials (first static
  rank tie), i.e. M1329-style constrained rollout maximum; champion action
  otherwise. It uses no extra trials and respects the floor.
- Treatment vs all controls shares identical evaluation worlds per root.

## Fresh cohort and seeds

- 512 fresh local nonofficial natural self-play games
  `9130000001-9130000512`, same frozen champion configuration and
  deterministic seat seeds `game_seed*10+seat`. For each game preselect
  actor seat uniform `{0,1}` and 1-based own turn uniform `{2,3,4,5,6,7}`
  using deterministic stream `9130009001+game_index`; play natural champion
  policy to that selected actor turn.
- Unreached or `bag_count < 20` roots are retained as zero-opportunity rows;
  primary gate denominator is all eligible (`bag>=20`) roots; all-512
  sensitivity reported. No timeout/fallback silently zeroed.
- Forecast label worlds: 4/root, `9130100001 + game_index*4 + w` (`w=0..3`).
- Evaluation worlds: 16/root, `9130200001 + game_index*16 + w` (`w=0..15`),
  disjoint from label worlds. Two continuation policies evaluated on the same
  16 worlds per root:
  - **C1 `static_equity`:** both seats use frozen deterministic
    static-equity rank-one to WESPA-double settlement (`finish_terminal_world`).
  - **C2 `reply_aware_guard1`:** both seats use frozen guarded native depth-1
    `SearchAgent(candidates=6, trials=1, rollout_depth=1,
    exact_endgame=False, candidate_pool="equity", reply_eval="max_score",
    rollout_utility="legacy", reject_score_sacrifice_override=True,
    total_decision_deadline_ms=1000, search_decision_deadline_reserve_ms=50,
    search_cooperative_movegen_deadline=True)` with deterministic per-world
    seat seeds `world_seed*10+seat` to settlement.
- Primary endpoint C1 terminal actor-minus-opponent spread averaged over 16
  worlds per root; C2 same as sensitivity. Record veto interaction on every
  root, changed legal fallback count, floor breach count (must be zero),
  all policy actions, timing, and paired root-cluster bootstrap 95% CI
  (20,000 resamples, seed `9130999001`).

## Decision gate (frozen)

Advance only if all hold:
1. at least **5% of natural veto roots** have a changed legal fallback
   (treatment differs from rank one), with zero floor breaches;
2. mean C1 `treatment - rank_one` per all eligible root is `>= +0.25` spread
   points with paired 95% CI lower bound `> 0`;
3. mean C1 `treatment - constrained_rollout` per all eligible root has paired
   95% CI lower bound `> 0`;
4. all roots complete, no selection/evaluation world overlap, parity/floor
   checks pass. Report C2 sensitivity and treatment vs tie-order placebo; a
   win only on selection/label worlds or only against placebo does not pass.
Failure closes SLATE-PRICE without retuning, extra seeds, support changes, or
external panel. Passing only authorizes a separate fresh confirmation; no
default change or strength claim.

Seed bands exact-boundary scan `9130[0-2][0-9]{5}` across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability` was zero before adding this file.
