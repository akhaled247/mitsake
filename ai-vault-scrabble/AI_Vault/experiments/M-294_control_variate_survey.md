# M-294 survey — low-cost rack-point control variate

**Decision:** test a mean-corrected opponent-rack tile-point control variate on the current parallel uniform-rack court. EX-270's exact board-conditioned bingo strata are closed after a crushed screen and a compute/deadline failure; do not retune that sampler or its trial count.

## External mechanisms reviewed

- Veness, Lanctot, and Bowling, [“Variance Reduction in Monte-Carlo Tree Search” (NeurIPS 2011)](https://proceedings.neurips.cc/paper/2011/file/d736bb10d83a904aefc1d6ce93dc54b8-Paper.pdf), applies common random numbers, antithetic variates, and control variates to stochastic game rollouts. The paper reports that control variates can improve search performance, while stressing domain-specific effectiveness and per-backup overhead. This supports testing a control variate in Mitsake's fixed-work rollout court; it does not establish that this particular variate will help Scrabble.
- González Romero, Alquézar, and Ramírez Flores, [*A Novel Computer Scrabble Engine Based on Probability*](https://upcommons.upc.edu/bitstreams/1339ae43-3d65-4015-8e11-3689e5572b23/download), describes Scrabble rollout scoring as point differential over candidate, opponent reply, and own counter, and documents the rule-based 50-point bingo bonus. This anchors the score-differential target and the need to account for rack composition.
- Katz-Brown and O’Laughlin, [“How Quackle Plays Scrabble”](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html), documents repeated shallow simulations of candidate moves and point-differential evaluation. This supports applying the variance correction to per-candidate rollout values rather than changing move generation or the opponent policy.

No source code or data tables are copied. The mechanism is a standard unbiased Monte Carlo estimator adaptation.

## Local evidence and transfer

EX-270 uniform control on seeds `20265791-20265795` completed 60,005 four-worker jobs, averaged 2,895.1ms/search decision, had 7/60 cap hits, and had no decisions more than 100ms late. The paired board-bingo treatment completed only 2,560 jobs, averaged 7,441.9ms, and was crushed. This favors a bookkeeping-only statistic over exact candidate-board pattern enumeration.

For a uniformly drawn opponent rack of size `k` from the unseen bag, the expected sum of tile face points is exactly `k * sum(unseen tile points) / unseen tile count`. For each sampled rack, define `X` as its total tile face points and `mu_X` as that exact expectation. Treatment replaces each raw rollout value `Y` with `Y_cv = Y + (X - mu_X)`. This is a fixed coefficient of −1 in the standard `Y - beta(X - E[X])` notation. The correction has zero expectation under uniform rack sampling and adds only a rack-point sum plus a scalar adjustment. Its effectiveness depends on whether opponent-rack face value is negatively correlated with Mitsake's net rollout value; the panel and per-candidate diagnostics will test that premise.

This package does not change the rack distribution, number of sampled racks, reply policy, move generation, rollout depth, or candidate allocator. Its single primary intervention is the fixed-coefficient mean-corrected rack-point control variate. The existing 64-trial, four-worker parallel court is held constant so compute remains directly comparable.

## Preregistered hypothesis

At identical uniform rack samples and matched compute, the rack-point control variate will lower per-candidate rollout-mean variance by at least 10% on average while preserving an unbiased mean, reduce noisy candidate reversals, and improve spread against `macondo-simming` without violating the deadline gate. The fixed coefficient is derived from the exact point-differential units and will not be fitted from panel outcomes.

The next strength seed block starts at `20265826` and was registered before this preregistration and any implementation. See [EX-271 preregistration](EX-271_rack_point_control_variate_preregistration.md) and the seed ledger.
