# M690 preregistration amendment 06

**Date:** 2026-11-16, before Tier 2 seed use and before any M690 policy outcome data.

Operationalize the preregistered support-freeze and paired interval procedure:

- After Tier 2 passes, collect development and held-out public roots on their separate seed frames. Before calculating any exploration or reference rewards, run a one-shot cohort freezer that recomputes native top-four support, verifies its legality, and persists its ordered placement keys and root identity for both splits. Freeze both outputs before development evaluation; held-out values remain unopened. During evaluation, recomputed support must match the frozen ordered support exactly or fail integrity.
- The primary paired position outcome is `UCB1 simple regret - PSSH simple regret` against reference batch 1. Estimate its mean over all valid held-out positions. Use a percentile bootstrap resampling whole public positions with replacement, 10,000 replicates, deterministic `random.Random(690690)` stream, and order-statistic endpoints at indices `floor(0.025*(B-1))` and `ceil(0.975*(B-1))` in the sorted bootstrap means. Report the interval and all per-position paired differences. This is a position-cluster interval because each position is one game cluster.

This amendment adds no data, changes no sample size, budget, primary metric, advancement threshold, or promotion rule. The cohort freezer and analysis source must be included in the implementation freeze before seed collection.
