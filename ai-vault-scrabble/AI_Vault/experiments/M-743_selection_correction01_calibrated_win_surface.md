# M743 selection correction 01: replace heuristic variance penalty with a calibrated win surface

**Date:** 2026-11-19. Issued before M743 preregistration, code, or seed use.

The M742 post-disposition slate selected an initial lead/volatility utility candidate. Source-level audit found that Mitsake already implements a Gaussian win-probability approximation in `mitsake/scrabble_native/src/search.rs` (`sigma = 18 + 8*sqrt(tiles_unseen)`, tempo offset 8), plus a separate empirical binary win-rate objective. An arbitrary variance-penalty coefficient would overlap existing `win_prob`/CVaR mechanisms and add a poorly justified parameter.

External source review found Quackle's published implementation explanation describes a win-probability lookup indexed by score differential and total unplayed tiles, estimated from Quackle-vs-Quackle games, specifically for lead protection and deficit recovery. This is independent source-level evidence for a *calibration* direction, not proof of transfer or a license to copy code/data. See Jason Katz-Brown, [How Quackle Plays Scrabble](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html). A tournament risk paper also formalizes that risk-taking changes with a lead, while warning that results depend on utility/contest assumptions: Krakel (2008), [Optimal risk taking in an uneven tournament game](https://doi.org/10.1016/j.jmateco.2008.02.002).

Correct M743's selected mechanism, still in Evaluation: fit only the existing probit surface's three interpretable parameters (intercept/tempo, base scale, and square-root tile-count scale) on fresh, game-clustered Macondo outcomes, with positivity constraints. Compare held-out Brier/log-loss against the frozen current surface. The model uses only public score margin and tiles-unseen count. This is a predictive model study; any engine integration/strength claim requires a separate preregistered paired experiment on fresh seeds after the model is frozen.

This correction narrows the prior slate hypothesis; it does not change family, seed policy, quality floors, champion, EX-182 thresholds, or any completed evidence. No M743 data or code exist yet.
