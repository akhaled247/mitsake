# M1281: cross-fitted local afterstate teacher

## Question and scope

Can a small CPU-only evaluator trained on Mitsake's own public action trajectories transfer to root action ranking better than the failed external Macondo teacher? This is a development diagnostic using only the completed M1279 fixed-root games. It creates no new game seeds, uses no M1272/M1253 terminal outcomes, and makes no production or champion change.

## Frozen method

Use M1279's eight frozen public views and only its depth1-search continuation games. Reconstruct each legal action trace and verify terminal spread/outcome against the recorded game. For each play, extract a mover-perspective, post-play/pre-refill feature vector containing board occupancy, board tile counts, remaining rack counts, row/column occupancy, score differential, move score, tiles played, bag size, opponent rack size, and zero-pass count. Hidden opponent rack, future draws, terminal result, and outcome-derived fields are excluded from features. Target is terminal match points for the player who made the action (win=1, draw=.5, loss=0). Exchanges and passes are replayed but omitted from training rows.

Fit one standardized ridge least-squares predictor, with an unpenalized intercept and fixed ridge lambda 10, separately in each leave-one-source-cluster-out fold. No hyperparameter search. Compare held-out action prediction MSE with the training-fold mean baseline. For each held-out root view, score the frozen equity and teacher root afterstates; choose the larger prediction. Compare this cross-fitted choice with the equity root on the exact paired depth1-search terminal worlds in M1279. Resample source clusters, then paired worlds within cluster, 20,000 times with fixed seed 128109001 for uncertainty. No claim of independent confirmation: this reuses M1279 worlds and is only a model-feasibility screen.

## Decision rule

Teacher work is promising only if held-out trajectory MSE improves over the fold-mean baseline and the cross-fitted root-choice match-point delta is positive with a strictly positive cluster/world bootstrap 95% lower bound. Otherwise close the approach; do not tune on these outcomes. Report cluster count, trajectory row count, root switches, W/D/L, spread, and compute cost. Any later confirmation requires newly registered, fresh development worlds.
