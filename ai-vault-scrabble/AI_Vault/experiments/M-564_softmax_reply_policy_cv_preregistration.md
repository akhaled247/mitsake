# M564 preregistration: grouped-CV softmax reply-policy likelihood

**Date:** 2026-11-13. **Class:** exploratory opponent-policy model diagnostic; no independent confirmation or strength claim.

## Question and hypothesis

M561 found immediate-score gaps between Macondo replies and a greedy max-score proxy. M563 found only a small static-equity rank shift over score rank at a 12-second Macondo context. Neither result tested a probabilistic choice model. M564 asks whether a softmax policy over a mixture of immediate score and static equity predicts Macondo's observed action better than a score-only softmax, out of game.

Hypothesis: a nonzero static-equity component improves held-out action log likelihood beyond a score-only softmax. This is a transfer from probabilistic choice modeling: `P(move | board, rack) ∝ exp(U(move)/temperature)`. It tests action likelihood with the true rack; it does not test rack inference or whole-game value.

## Data, split, and candidate models

- Use only the 20 complete M563 games at Macondo v0.13.9 `SIMMING_BOT`, 12-second context, seeds 20269778-20269797. M563's turn stream has already been frozen and integrity checked. M561 and the infeasible M562 cohort are excluded.
- Reconstruct each actual play from the unique legal board-transition delta and true rack. Exclude actual exchanges from model fitting; report their count. Require all action/rack/transition checks to pass.
- Five outer folds are fixed by `game_index % 5`; each fold tests its four held-out games and trains on the other sixteen. No row from a held-out game may select hyperparameters.
- For each legal play, define `U_lambda = (1-lambda)*score + lambda*static_equity`, with `lambda ∈ {0, .25, .5, .75, 1}`. Define choice probability by softmax of `U_lambda / temperature`, with temperature in `{1,2,4,8,16,32,64,128}`. The control is the nested score-only family (`lambda=0`) with its temperature selected on training games. The treatment selects both lambda and temperature using training-game total log likelihood.
- Primary observation is held-out per-play log-likelihood improvement, treatment minus control. Average within each held-out game, then equally across the 20 game clusters. Use a 20,000-replicate game-cluster bootstrap (seed 564).

## Decision rules and limits

Support for a practically useful leave-aware choice model requires the lower 95% cluster-bootstrap bound to exceed **+0.05 nats per play**. Falsify the positive-direction hypothesis if the upper bound is <=0. Otherwise classify as inconclusive. Report selected parameters by fold, exact action-set coverage, and score regret descriptively; do not tune after seeing held-out results.

This is exploratory model selection on M563, whose secondary rank pattern motivated the model family. It cannot serve as an independent confirmation even with grouped cross-validation. A positive result only selects a fixed candidate for a new prospective cohort (M565); no opponent-model implementation, strength, default, champion, or promotion claim follows. If the treatment is not supported, do not repeat this grid unchanged.
