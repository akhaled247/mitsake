# M739 preregistration: cross-fitted conditional reply choice

**Date:** 2026-11-19. **Primary family:** Opponent action or reply policy. **Status:** seed-free Tier 1/2 protocol only; no source seeds reserved. **Lineage:** selected by `M-739_post_disposition_three-family_slate.md` after M738 infrastructure-only disposition. Family streak advances to 1 only if the decision mechanism reaches evaluation.

## Question and causal hypothesis

Can a pooled conditional-choice model over the complete legal play set predict Macondo's move choices better than a strong fixed equity-softmax model by learning distinct score, leave, bingo/tile-use, and board-exposure weights? The causal mechanism is candidate-relative utility: score-only/equity-only temperatures tie several action attributes to a fixed ratio, while a conditional logit estimates their tradeoffs from observed choices. The model receives the sampled acting rack only through its legal candidate set and per-action features at inference.

The main alternative explanations are (1) existing equity already captures the relevant choice ordering, (2) apparent gains are profile/game leakage, (3) the linear choice family is misspecified, or (4) prediction improvement does not improve decisions or competitive strength. M615's finite three-type mixture did not advance (+0.00979 nats/play vs fixed T4; interval [-0.05568,+0.09683]); M704 found profile-specific phase-temperature heterogeneity but no decision/strength evidence; M673's minimax selector was inconclusive; M729 did not evaluate its strength mechanism. None of their outcomes/data will be reused for fitting or scoring.

## Frozen model and feature contract

For legal play `m` in state `s`, form a fixed six-dimensional vector from the actual actor rack, pre-move board, and legal move:

1. `score / 20`;
2. `leave_value / 10`;
3. `exposure_penalty / 10` (positive means more exposed premium access);
4. tiles placed divided by 7;
5. bingo indicator;
6. `score/20 * (1 - min(bag_count, 100)/100)` (bag-phase interaction).

Use Mitsake's frozen NWL23 `equity`, `leave_value`, and `exposure_penalty` functions and the exact legal move generator to derive these attributes. No actor/profile ID, seed, game index, turn index, chosen-action identity, future event, hidden opponent rack, or search-seat rack is a feature. The actor rack is consumed to enumerate the actor's legal choices and their leave; it is not serialized as a predictor input. Non-play actions and terminal settlement rows are integrity-checked and excluded from play-choice likelihood.

The treatment is a shared pooled conditional logit `p(m|s)=softmax(X_m beta)` with the fixed six features, L2 penalty `0.01 * ||beta||^2/2` on mean negative log likelihood, deterministic float64 Newton/line-search optimization, zero initialization, and convergence tolerance `1e-9` (maximum 200 iterations). No feature selection or hyperparameter selection is allowed. The training-only control chooses one temperature from `{2,3,4,6,8}` for `softmax(equity/T)` independently per opponent profile. This makes the comparator at least as flexible by profile and keeps the pooled treatment free of profile labels.

## Tier 1/2 preregistered feasibility fixture

Before implementation, use only synthetic legal-action feature matrices, never archived or live Macondo rows. Require: probabilities are finite, strictly positive, normalized, and invariant to adding a constant to all utilities; permutation of actions permutes probabilities; training recovers a known synthetic conditional-logit distribution to maximum absolute probability error `<=1e-6`; zero-feature equal alternatives receive equal probability; deterministic repeated fit is bit-identical; invalid/NaN features fail closed; and an end-to-end NWL23 board/rack fixture reconstructs a unique played move and emits exactly the registered six finite features per legal play. Add an explicit feature audit that rejects forbidden metadata keys and demonstrates that changing a private rack without changing the public state is impossible at the predictor API boundary (only supplied legal-action rows/features are accepted).

Tier 2 synthetic gate: 100 deterministic generated choice sets, 8-30 alternatives each, coefficients fixed in the test, sampled choices from the exact model using a frozen PRNG; fitted likelihood must exceed the null model and recover the generating probabilities within the registered tolerance on a separate fixed matrix. Runtime cap: 5 seconds for 10,000 synthetic rows on the local CPU. Any failure stops before source collection. Passing establishes implementation feasibility only.

## Fresh-data stages (not yet authorized for collection)

Only after Tier 1/2, code freeze, source/binary/config audit, and fresh-seed collision audit may M739 reserve new Macondo seeds beginning at or above the recorded next fresh seed 20296938. Never use M729's retired seeds 20296818-20296877, M738 events, or M615/M704/M673/M729 turn streams, public roots, action labels, or outcome artifacts. Pin Macondo v0.13.9, NWL23, HASTY and SIMMING profiles, seat balance, collector settings, and all source/runtime hashes. Proposed cohort size is 20 complete games/profile for development and 20/profile for independent confirmation; one game is the resampling unit. Each launched stage is one-shot with no replacement seeds, subject to seed ledger and resource preflight. Do not collect confirmation unless development advances.

For each stage, require >=15 complete games/profile and >=200 eligible plays/profile, unique legal replay for every scored choice, tile/rack conservation, zero search-seat rack leaks, and pinned version/lexicon identity. Split whole games into four deterministic folds stratified by profile and seat. Each heldout fold is scored only by models fit on other complete games; no turns from a game cross a fit/score boundary. Treatment coefficients pool the training profiles without profile IDs. For each profile, select its control temperature using only that fold's training games. Equal-weight game means; report pooled and profile-specific effects, calibration, action counts, runtimes, and bootstrap 95% CIs stratified by profile and resampled by complete game.

Primary metric: conditional-logit minus training-selected fixed equity-softmax log probability per eligible play, averaged within game and equally over games. Development advances only if the pooled point estimate is >= +0.02 nats/play, both profile point estimates are > -0.02, minimum coverage passes, and all integrity gates pass. Confirmation supports predictive improvement only if its stratified game-cluster 95% CI lower endpoint is > +0.02 nats/play and each profile's 95% CI lower endpoint is > -0.05. An integrity-passing confirmation upper endpoint <=0 is evidence against this model family on this cohort; all other cases are inconclusive. Do not retune or inspect confirmation outcomes before a development pass.

## Falsifiers, limits, and promotion boundary

Reject the registered predictive mechanism if it misses the development gate; classify an adequately covered confirmation with upper CI <=0 as evidence against it. Leakage, replay, optimizer, or resource failure is an implementation/protocol failure, not evidence for or against the behavioral hypothesis. A predictive pass is not a strength claim. Only a separate preregistered, compute-matched, fresh-seed decision/playing-strength experiment can test whether this policy improves choices in search; the official Macondo ladder and champion gates remain unchanged. No production integration, default, champion, seed threshold, benchmark definition, or promotion criteria change is authorized here.

## Reproduction / source provenance

External mechanism audit and source URLs are recorded in `M-739_external_research_transfer.md`. No external code or data are copied. Archived M615/M673/M704/M729 artifacts are consulted for factual mechanism/protocol audits only and are excluded from all M739 fitting/evaluation. Record exact reproduction commands and hashes in the Tier 1/2 result and subsequent freeze before any source data access.
