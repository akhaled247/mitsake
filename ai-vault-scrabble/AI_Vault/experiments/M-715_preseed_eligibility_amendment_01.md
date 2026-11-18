# M715 preregistration amendment 01: target-policy move-count eligibility

**Date:** 2026-11-17, before any M715 reserved source seed or cohort use. The preregistration and M714 model remain unchanged.

## Evidence and change

The first seed-free target-agent preflight found no root satisfying the original 12-40 legal-action restriction across 20 deterministic SearchAgent-vs-Greedy fixtures advanced through the registered turn window. Its initial opening-position timing smoke also had 173 legal actions, confirming that the upper bound excludes ordinary SearchAgent contexts. The preflight did not create a cohort, evaluate M714-model regret, or invoke any registered M715 source seed.

Amend the eligible legal-play count from **12-40** to **12-300**. Keep turns 8-40, bag 1-80, full acting rack, positive opponent rack, one root per game, candidate support 12, and every other criterion unchanged. The broader count is required to observe the target SearchAgent root distribution. Since the frozen model was trained only on roots with at most 40 legal actions, M715 now explicitly measures a combined policy-state and legal-count distribution shift. Report heldout results separately for legal counts 12-40 and 41-300, but do not adapt the model or primary aggregate to these strata. The upper bound 300 is fixed before reserved seed use and protects the bounded move-generation/runtime protocol.

## Decision and limits

The registered hypothesis, treatment, control, native reference, sample quota, call budgets, primary contrast, bootstrap, decision thresholds, and promotion boundary are unchanged. The experiment can now answer whether the frozen model transfers to the broader current-SearchAgent decision context; it cannot isolate legal-count shift from other context changes. If fewer than 16 eligible roots arise under 12-300 in the fixed frame, stop as infeasible without further eligibility changes or replacement seeds.

No reserved M715 seed was accessed. M714 heldout outcomes were not used to tune the frozen M714 model or M715 thresholds. Preserve the failed seed-free preflight as `M-715_tier1_validation_attempt2_failure.json`; the earlier opening-root check remains `M-715_tier1_validation_attempt1.json`.
