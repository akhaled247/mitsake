# M642 preregistration: leave-weighted action likelihood in rack posterior

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, hidden-information modeling (new family after Data-family streak 2). **Class:** hidden-rack composition prediction; no strength claim.

## Hypothesis

For the first eligible high-bag observation in each fresh NWL23 Macondo game, updating the public unseen-tile prior with the action likelihood `softmax((score + 1.25 * leave_value)/6)` improves the next observed opponent rack-composition prediction versus the same posterior using `softmax(equity/6)` (equivalent to gamma=1 on NWL23 KLv2), with a game-cluster 95% bootstrap CI whose upper endpoint is below -0.00001 normalized Brier points.

M641 established action-choice prediction on the observed actual rack. M642 tests the unverified transfer across hypothetical racks. Do not tune gamma or particle settings on M641/M638 game outcomes. M641 and M638 turn streams/labels are not M642 data.

## Frozen design

- Collect exactly 80 fresh games, Macondo v0.13.9 `SIMMING_BOT`, NWL23, seeds 20271143-20271222, one thread, 12-second helper context, 16 plies/game, same search configuration as M640/M641, and 7,200-second hard cap.
- Public replay selects at most the first state per game meeting the unchanged M638 high-phase selector: search-side decision after at least five search-side plays; bag before the prior opponent play and current bag are both >=10; prior opponent action is a play of 1-6 tiles; valid previous/current public views and observed action. Never use the actual hidden rack for selection or prediction. Require at least 60 distinct selected game groups before making posterior calls; otherwise stop label-blind as cohort infeasible and retire the whole block.
- At each selected state, run baseline gamma=1.0 and treatment gamma=1.25 with identical proposal RNG seed, 64 particles, normalized full-support softmax, 64-rack batches, 500ms inference budget per arm, deadline-aware partial-batch handling, and no adaptive particle expansion. Freeze both public prediction vectors and diagnostics before rack labels are opened.
- Score the 27-type normalized rack-composition Brier on the actual opponent rack at the current selected state. Primary delta is treatment minus baseline, equally weighted by game. Use 20,000 whole-game bootstrap resamples, seed 64250001.

## Integrity and decision gates

Before any panel data, Tier 1 must establish: gamma=1.0 native probabilities match the existing equity-softmax implementation within 1e-12 on NWL23 KLv2 fixtures; gamma=1.25 native scalar, batch, and budgeted paths match an independent all-legal-play Python reference; probabilities sum to 1, unsupported observed actions receive 0, and invalid coefficients/temperatures are rejected. The update integration must preserve common proposal draws and all public rack/bag/tile conservation rules. Tier 2 must show the 64-particle inference work completes within 500ms in at least 75% of calls for both arms on a synthetic or excluded feasibility fixture. If not, stop before Macondo collection, record the reason, and retire the reserved block; do not increase the cap after seeing labeled outcomes.

Panel integrity requires complete seed/game/turn coverage, public transition replay, exact Macondo rack-label replay, no search-rack leakage, legal observed-action support, frozen predictions before labels, and exact source/runtime hashes. Support requires >=60 eligible game groups. The registered predictive gate passes only if the primary 95% CI upper endpoint is < -0.00001, both posterior update fractions are >=75%, and treatment-minus-uniform mean Brier is <=+0.00010. Evidence against a useful gain requires the primary 95% CI lower endpoint > -0.00001 with support/integrity passing. All other outcomes are inconclusive/infeasible. Report ESS, zero-likelihood particle fraction, fallbacks, and per-arm runtime descriptively.

No action selection, strength, EX-182, production, default, champion, or promotion inference follows from a rack-prediction pass. No M642 labels may be used to retune gamma or gates. Any later search integration requires its own family-appropriate preregistration and strength evaluation.

## Source and reproduction

Mechanism transfer: Richards and Amir (2007), *Opponent Modeling in Scrabble* (IJCAI), Bayesian prior updated by observed-play likelihood. M641's fixed coefficient is the only likelihood treatment. The current updater's scalar, batch, and deadline-aware equity paths must all be covered by the implementation freeze. No external code is copied.

Seed reservation: 20271143-20271222 in `docs/plan/benchmark-seeds.md`. No retries, replacements, conditional seeds, or pooling. Reproduction commands, implementation/freeze/prediction hashes, panel, turn stream, label audit, analysis, and result report will be recorded before disposition.
