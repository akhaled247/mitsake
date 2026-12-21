# M1235 preregistration: out-of-cluster MAGPIE full-action policy prediction

## Question and cohort

Can a small conditional choice model predict MAGPIE's exact legal play choice better than a score-only choice model on unseen M1089 source-seed clusters? Freeze M1089 and the installed NWL23 lexicon by SHA-256. Include every completed MAGPIE play decision with `bag_count >20`, a seven-tile actor rack, a generated legal play set, and an exact parsed match for the logged move. Exclude pass/exchange decisions because this screen models selection among legal plays. Stop if trace replay, legal generation, or logged-action matching is incomplete. No filtering by outcome, bingo status, or score margin.

## Models and split

Use the five fixed cluster folds from M1233: sorted source-seed clusters, eight clusters per fold, both seat-swapped games held together. For each decision, each legal action has four features: immediate score / 100, existing `leave_value` / 20 for the post-play rack, placements / 7, and a seven-tile bingo indicator. Fit conditional multinomial logistic choice by regularized maximum likelihood (`L2=1.0`, fixed Newton solver, standardize features using training legal actions only). Baseline is the same model with immediate score only. Use no outcome or result-derived features. Predict each held-out decision's probability for the exact logged action.

## Gate and reporting

Primary metric is baseline minus candidate mean held-out negative log likelihood in nats per MAGPIE play decision. Bootstrap 20,000 replicates over the 40 source-seed clusters, resampling clusters with replacement and then pooling their decisions; fixed seed `12350001`. Advance only if the mean reduction is positive and the two-sided percentile 95% CI lower bound is strictly positive. Secondary: exact top-1 action accuracy for both models, per-phase NLL reductions, legal/action replay counts, fit convergence and runtime. No root-transfer or strength inference from a prediction pass.

## Integrity

Freeze position eligibility, action features, solver, folds, regularization, bootstrap and gate before fitting. Persist per-decision held-out NLL and top-1 outcomes with cluster hashes, plus fold model coefficients/scalers and input hashes; do not persist rack strings, board/action identities, or private tile identities. Independently replay held-out predictions, metrics and cluster bootstrap from saved numeric records. A failed integrity run is preserved and cannot be pooled with a corrected run.
