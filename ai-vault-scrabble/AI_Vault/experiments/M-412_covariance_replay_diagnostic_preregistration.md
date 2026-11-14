# M-412 retrospective covariance diagnostic preregistration

## Purpose and limits

M-412's paired knowledge-gradient (PKG) allocator models challenger-minus-baseline means independently, even though every challenger difference contains the same baseline value on the two initial common worlds. This retrospective diagnostic asks whether the already-frozen M-412 holdout returns show material dependence across challenger differences and whether pairing with the baseline reduces per-world variance.

This is a post hoc mechanism audit on the exact M-412 roots and holdout random streams. It is not an independent experiment, does not compare policies, does not alter the primary M-412 result, and supports no strength claim. The hypothesis and summaries are registered before replaying the holdout evaluator.

## Frozen data and procedure

- Reconstruct exactly the 30 M-412 roots using its frozen selector, trace, audit, lexicon, and native evaluator.
- Reuse each root's exact M-412 holdout seed and world-seed schedule; evaluate all 12 candidates on each of the 128 worlds.
- Verify regenerated candidate means match the M-412 archived holdout means within 1e-8 points. Any mismatch invalidates the covariance summaries.
- For each root, compute (a) mean pairwise Pearson correlation among the 11 challenger-minus-rank-0 return series, (b) mean correlation of each challenger value with rank-0 value, and (c) mean ratio `Var(Vj-V0)/(Var(Vj)+Var(V0))`. Summarize root-level values overall and by phase using descriptive means/medians/ranges only.
- No significance test, confidence claim, threshold selection, candidate ranking, or policy decision will use these summaries.
- Preserve per-root summaries, input hashes, runtime, and output rows. Bound runtime at 180 seconds/root and 1,800 seconds overall.

## Amendment before replay continuation

The first launcher attempt failed before evaluation because the repository root was absent from `sys.path`; it used zero evaluator calls. The first corrected invocation evaluated all 1,536 candidate-world pairs for root 0 and reproduced its archived holdout means, then raised `StatisticsError` because at least one return series was constant and Pearson correlation is undefined. No root summary was flushed. The error is retained in the original progress journal.

Before continuing, amend the descriptive estimator to report defined and undefined correlation-pair counts, average only defined Pearson correlations, and emit null when none are defined. Likewise exclude only mathematically undefined zero-denominator variance ratios and report their counts. No root, return, metric definition for defined pairs, or decision rule changes. Preserve the failed artifacts and write the full replay to a new output path ending `_retry1_results.json`; do not overwrite the first attempt.

## Falsification and interpretation

The dependence-misspecification explanation is weakened if challenger-difference correlations are near zero and paired-variance ratios are near one. Material positive correlation or variance reduction would establish that the independent-mean approximation omits observable dependence, but would not prove that a correlated KG allocator improves selection. That requires a separately preregistered comparison on a new public-position cohort.

Primary source transfer: Frazier, Powell & Dayanik (2009), correlated multivariate-normal beliefs in ranking and selection, https://doi.org/10.1287/ijoc.1080.0314. This diagnostic estimates empirical return dependence only; it does not establish that a Gaussian prior over true move values is appropriate.
