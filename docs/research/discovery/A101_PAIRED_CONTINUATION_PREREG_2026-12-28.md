# A101 paired continuation advantage: local development preregistration

**Status:** frozen before training/holdout outcomes. Local development screen
only; default-off; no external panel, no strength claim, no promotion, no
official seeds. Budget <=45 min local, <=2 workers, matched <=5 s/decision.

## Equivalent-prior check (before running)

E03 learned a guard from one-reply rollout labels; E01/E02 used handcrafted
local board residuals; S02 used handcrafted MLMC values; M1443 evaluated a
frozen contrastive spatial proposal on paired terminal continuations; M1482
tested root exchange with terminal playouts. None trained a public-feature
action-value model on randomized paired actions with through-game terminal
margin labels across early/midgame. This is a distinct target and sampling
design; not E03 guard training and not a continuation residual.

## Design and model (frozen)

- **Roots:** fresh local synthetic public states from disjoint game seeds.
  Prefixes are generated with deterministic static-equity moves at ply counts
  cycling `(3,5,7,9,11,13)`; require `bag_count >= 20`, opponent rack > 0 and
  at least two top-six static-equity legal plays.
- **Candidate support:** frozen `native_rank_search_candidates(view, 6,
  "equity")`. Frozen native reference action: champion `SearchAgent` default
  court (`candidates=6,trials=4,rollout_depth=1, exact_endgame=True,
  reply_eval=max_score, rollout_utility=legacy, reject_score_sacrifice_override=
  True, total_decision_deadline_ms=5000, reserve=250ms`) on that root.
- **Training pairs:** per training root, sample 4 distinct unordered pairs
  uniformly from the top-six support using a root-specific pair RNG seed.
  Evaluate every action needed by those pairs on 2 common coherent public
  deals sampled without replacement from the root public unseen via
  `make_public_world(view, world_seed)`, then play to settlement with the
  frozen static-equity continuation policy. Label = mean over deals of
  terminal search-actor spread action_i minus action_j. No hidden rack,
  ordered bag, or outcome feature enters the feature vector.
- **Public action features (12, fixed scales):**
  `[score/50, leave_value/20, placements/7, bingo_flag, exposure/10,
  blank_kept, S_kept, vowels/7, leave_points/30, duplicates/2,
  main_word_len/7, words_count/3]`. `exposure` is existing geometric TW
  exposure; `leave_value` is KLV2; blank/S/vowels/points/duplicates are from
  the actor's retained leave; `main_word_len`/`words_count` are from the played
  word(s). All inputs are actor-local choice-time public/own-rack information.
- **Model:** linear difference model `delta = w · (phi(a) - phi(b))` fitted by
  ridge regression with fixed L2 `alpha=10.0` (no intercept, no hyperparameter
  search). Runtime action score `s(a)=w·phi(a)`; select max top-six score
  (ties keep earlier support order); reapply original score-sacrifice guard
  (if selected raw score < static-equity top raw score select static-equity
  top). Model weights are frozen after training and before holdout.
- **Seeds (all fresh, collision-checked against repo; no archived replay):**
  training root game seeds `8810100001-8810100080`; training deal world seeds
  `8810200001-8810200160`; training pair RNG seeds `8810300001-8810300080`;
  training native-agent seeds `8810400001-8810400080`; holdout root game seeds
  `8810500001-8810500060`; holdout deal world seeds
  `8810600001-8810600240`; holdout native-agent seeds `8810700001-8810700060`;
  bootstrap RNG seed `8810800001`. Exact numeric-boundary collision scan over
  `docs`, `mitsake`, `ai-vault-scrabble`, `observability`: 0 hits.

## Holdout gate (independent roots/deals; group by root game)

60 fresh holdout roots (one root per game seed), 4 independent coherent public
deals per root. For each root evaluate all six supported actions on all four
common deals with static-equity terminal continuation and compute:

1. **Top-choice regret:** per root best held-out action mean spread among top
   six minus native/model action mean; gate `mean(regret_model) <
   mean(regret_native)`.
2. **Paired all-root spread:** per-root mean over deals of
   `spread(model) - spread(native)`; mean and 20,000-resample root-cluster
   bootstrap 95% CI; gate lower bound `> 0`.
3. **MP delta:** per-root mean over deals of terminal MP(model) - MP(native)
   (1/0.5/0 for win/draw/loss); gate mean `>= 0`.
4. **Activation:** model-selected action differs from native action at least
   `>= 5%` of eligible holdout roots; report all-root coverage.
5. **Parity/tests and clocks:** opt-in default-off `SearchAgent` integration
   with default-off native parity, legality/guard/determinism tests, and
   model-decision timing under matched 5 s clock.

Failure of any gate / invalidity closes the route without retuning; no external
panel, official seeds, promotion, or default change.
