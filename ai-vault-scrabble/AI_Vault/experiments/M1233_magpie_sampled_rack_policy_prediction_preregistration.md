# M1233 preregistration: rack-conditioned MAGPIE bingo conversion

## Question and hypothesis

When a sampled MAGPIE rack has at least one legal bingo, can a fixed low-capacity model predict whether MAGPIE selects a bingo? M1232's public-state model did not predict this choice. The new mechanism conditions on a belief-world opponent rack and its generated action set, which Mitsake can construct inside a sampled hidden world.

Advance to a separate root-transfer preregistration only if held-out conditional log-loss reduction over a phase-only baseline is positive with a 40-seed-cluster bootstrap 95% CI lower bound above zero, and Brier reduction is nonnegative. Otherwise reject this rack-conditioned policy model for this profile. This is prediction evidence only.

## Fixed cohort and features

- Reuse M1089's 80 games, joined by `(source_seed, magpie_seat)`, and local NWL23 lexicon. Record trace, lexicon, preregistration, and runner hashes.
- One row per early/middle MAGPIE decision (`bag_count > 20`) for which exact legal generation finds at least one seven-tile play. Label 1 iff the recorded action is a legal bingo; label 0 for another legal play, exchange, or pass. Existing M1229 counts fix expectations at **159** available-bingo decisions (108 early, 51 middle), of which **118** select a bingo (87 early, 31 middle). Any mismatch is an integrity stop.
- Fold by the M1232 rule: sort all 40 source seeds and assign consecutive blocks of eight to each of five folds. Both seat-swapped games stay together. Train only on four folds; produce one prediction per held-out available-bingo decision.
- Baseline: logistic regression on phase-mid indicator only. Candidate: logistic regression with the same eight M1232 observable-state features plus sampled-rack/action-set features: MAGPIE rack vowel count, blank count, face value; `log1p` legal bingo count; best bingo score/100; best non-bingo score/100; and their score difference/100.
- Both use training-fold standardization, L2 penalty 1.0, unpenalized intercept, deterministic Newton/IRLS, maximum 50 iterations, tolerance 1e-8. No feature or parameter tuning after results.
- M1089's actor-only rack is used only to form held-out rack-conditioned examples. At deployment the same features must come from each rack sampled from public unseen tiles, never from a hidden actual rack. Treat prediction results as an optimistic conditional generalization diagnostic.

## Metrics and uncertainty

Primary: per-decision held-out log-loss reduction `phase baseline - rack-conditioned model` on the 159 available-bingo examples. Secondary: Brier reduction and early/middle metrics. Bootstrap 20,000 times over 40 source-seed clusters, sampling clusters with replacement and pooling available-bingo rows within each replicate. Fixed bootstrap seed is recorded. Do not stratify the primary metric by game outcome.

## Limits

The cohort is selected on actual hidden rack availability and the test features use MAGPIE's actual rack, so this is not end-to-end public-information calibration. It only asks whether action selection is predictable conditional on a rack and legal bingo set. The fixed action features omit leave equity, board exposure and longer continuation. Passing does not establish root transfer, game strength, or a production improvement. No source/default changes, match seeds, or champion changes.
