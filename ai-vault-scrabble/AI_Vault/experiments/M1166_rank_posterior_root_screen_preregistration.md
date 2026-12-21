# M1166 preregistration: rank likelihood in hidden-rack posterior root choice

**Question:** Does the held-out calibrated geometric rank likelihood improve public root choice under a one-reply max-score proxy compared with the opt-in observed-play softmax posterior?

## Fixed model and cohort

- Use M1165's unchanged `lambda=0.262`; no refit or threshold tuning.
- Use M1126 control traces, clusters 31–40. Select at most one eligible view per cluster and bag phase (early `bag>=45`, middle `20<=bag<45`), deterministically by game index then ply. Include only transitions with a legal Quackle play and the later Quackle decision-start needed to recover the post-action rack. Freeze public views, observed actions, six-root set, and common-random-number proposal seeds before reading those private racks. Minimum interpretable cohort: 12 views with both phases represented; otherwise stop without inference.
- For each hidden-rack proposal, sample the prior opponent rack conditioned on containing the observed play tiles, apply the public draw/refill transition, and score the observed action under three models: public conditional prior (uniform), existing normalized score+KLV2 softmax at T=3, and M1165 geometric rank likelihood `exp(-0.262*(rank-1))/Z_N`. Rank ties use score then existing `tie_key`, matching M1165.
- On each fixed six-root set, choose by `root score + KLV2 leave - posterior expected opponent max legal score`. Compare each selected root on the exact later Quackle rack. Root sets, samples, legality, and tile transitions must be identical across likelihood arms.

## Primary gate and limits

Primary: reduction in mean exact-rack regret (points) versus T=3 softmax. Advance only if the rank model reduces regret by at least 0.25 points/root decision, the paired cluster-bootstrap 95% CI lower bound is >0, it changes at least 3/20-or-more available roots, and neither early nor middle stratum regresses by more than 1.0 point. Also report tile-marginal Brier score, root-change rate, regret vs uniform, phase counts, legality, effective sample size, and runtime. If fewer than 12 valid views or any integrity check fails, stop with no inference.

This is a small frozen-trace decision-quality screen, not win probability, strength, or a champion test. The Quackle rack is retrospective scoring truth only. No production/default change, matches, or seeds. A pass permits an opt-in implementation experiment only.
