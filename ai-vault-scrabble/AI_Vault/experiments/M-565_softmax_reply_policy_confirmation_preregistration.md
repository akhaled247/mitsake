# M565 preregistration: prospective softmax reply-policy confirmation

**Date:** 2026-11-13. **Class:** independent fresh-cohort action-likelihood confirmation; not a strength panel.

## Hypothesis

M564's grouped CV on M563 suggested that a softmax over Mitsake static equity predicts Macondo SIMMING_BOT's selected plays better than a separately calibrated score-only softmax. M564 selected the full-equity utility in all five folds, with temperature 4 in four folds and 8 in one. M565 tests fixed settings prospectively on new games.

## Frozen collection and models

- Collect 20 fresh NWL23 games, seeds 20269798-20269817, against pinned Macondo v0.13.9 `SIMMING_BOT` with a fixed 12-second action context. Use the EX-182 Mitsake configuration, one Macondo thread, pinned helper/data/lexicon, and post-choice Macondo-rack telemetry. No replacements or retries; stop at the first Macondo panic or 3,600-second cap.
- For every uniquely replayed legal Macondo play, evaluate all true-rack legal plays and the actual action under two fixed choice models:
  - Treatment: `P(m) ∝ exp(static_equity(m)/4)`.
  - Control: `P(m) ∝ exp(score(m)/8)`.
- No parameter fitting, model selection, or threshold changes are allowed on M565. Exchanges are excluded from likelihood scoring but included in integrity checks.

## Primary metric and decision rule

For each play, compute `log P_treatment(actual) - log P_control(actual)` over the complete legal play set. Average within game, then equally across complete games. Use 20,000 game-cluster bootstrap replicates, seed 565.

Support for the fixed leave-aware model requires the lower 95% interval bound to exceed **+0.05 nats per play**. Falsify the positive-direction hypothesis if the upper bound is <=0; otherwise report inconclusive. Minimum feasibility is 15 complete games and 200 legal plays; do not replace an infeasible cohort.

## Integrity and limits

Require correct pinned v0.13.9 executable/helper labels and hashes, exact true-rack isolation, unique legal board-delta reconstruction, terminal playout settlement separation, exchange legality, draw transitions, and 100-tile conservation. Any unexplained mismatch invalidates the cohort. Freeze the collector, analyzer, data, lexicon, binaries, and thresholds before computing action log likelihoods.

M565 tests action-choice prediction for one Macondo build at a declared 12-second budget. A positive result does not establish rack posterior calibration, tactical value, game-strength improvement, or promotion. It only justifies a separate rack-inference or strength experiment using the frozen model.
