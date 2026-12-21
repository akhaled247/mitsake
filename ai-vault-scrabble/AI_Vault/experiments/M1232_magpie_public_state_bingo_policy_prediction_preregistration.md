# M1232 preregistration: predict MAGPIE bingo selection from Mitsake-observable state

## Question

Can a fixed, low-capacity model predict whether MAGPIE actually selects a bingo from information Mitsake has at that decision: public board, score, bag, and Mitsake's own rack? This tests whether M1231's opponent-action signal is predictable out of sample, rather than only associating with game outcomes.

## Data and target

- Use only the 80 completed M1089 games (40 source-seed clusters with both seat-swapped games), input trace hash recorded by the runner.
- One row per MAGPIE `completed_decision` with `bag_count > 20`. Target is 1 exactly when the logged action is a legal seven-tile play; target is 0 for a non-bingo play or exchange. Do not condition rows on whether a bingo was available, because that depends on MAGPIE's hidden rack.
- Use the actor's board, scores, bag count, and consecutive-zero count, all public. Add **Mitsake's own rack**, recovered from the immediately following Mitsake actor view in the same `(source_seed, magpie_seat)` game; that rack is unchanged by MAGPIE's move and was available to Mitsake when predicting. Never use MAGPIE's rack, MAGPIE-perspective `unseen`, game outcome, source seed, turn index, or post-MAGPIE board/action as a model feature.
- If a row lacks a following same-game Mitsake view, exclude and report it; do not impute from MAGPIE's hidden rack. Expected complete data is 40 clusters and roughly 600 decisions; exact counts are determined before fitting and recorded.

Pre-fit trace-only preflight (no bingo labels or model metrics inspected): exactly 651 MAGPIE decisions meet `bag_count > 20` (604 plays, 47 exchanges), all have an immediately following same-game Mitsake actor view, and they cover all 40 source-seed clusters. The fixed analysis cohort is therefore 651 rows; all remain subject to same-game join validation.

The already completed M1229 count implies 118 selected bingos in this cohort (87 early, 31 middle). M1232 must reproduce that label total from the trace before fitting; a mismatch is an integrity stop.

## Frozen predictor and validation

- Features: phase-mid indicator (`bag_count <= 45`), bag count/100, MAGPIE score margin/200, occupied board tiles/100, consecutive zeros/6, Mitsake-rack vowel count/7, blank count, and total tile face value/40. No feature selection or tuning after seeing held-out metrics.
- Baseline: logistic regression on phase-mid only. Candidate: logistic regression on the full fixed feature list. Both use training-fold standardization and L2 coefficient penalty 1.0 (intercept unpenalized). Deterministic Newton/IRLS fit, at most 50 iterations, convergence tolerance 1e-8.
- Five-fold cross-validation grouped by source seed: sort the 40 unique seeds and assign consecutive blocks of eight to each fold. Both seat-swapped games from a seed remain together. Training folds and test predictions are frozen by this rule; no per-row or game-level random split.
- Primary metric: paired held-out log-loss reduction `baseline - candidate`, summarized as the equal-weight mean of the 40 seed-cluster means. Secondary: Brier-score reduction and phase-specific log loss. Bootstrap 20,000 times over the same 40 source-seed clusters with a fixed reported seed.
- Advance to a separate root-transfer preregistration only if the mean log-loss reduction is positive, its cluster-bootstrap 95% CI lower bound is above zero, and mean Brier reduction is nonnegative. Otherwise reject this predictor family for this panel. Passing is prediction evidence only, not strength or policy-transfer evidence.

## Integrity and limits

Extract the row features and labels once; record trace and lexicon hashes, cluster and row counts, fold membership, solver convergence, coefficients, and held-out predictions keyed only by hashes of `(seed, seat, turn index)`. Keep rack identities and board/action identities out of result artifacts. Independently replay feature extraction, fold assignment, metrics, and bootstrap from the saved numeric predictions. No game seeds, public input data, source/default changes, or champion changes. No criterion changes after results.
