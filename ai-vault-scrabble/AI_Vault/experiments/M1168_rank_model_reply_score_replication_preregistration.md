# M1168 preregistration: independent replication of rank-model reply-score prediction

M1167 showed a large but uncertain point estimate. This is an unchanged replication: no lambda, estimator, sample count, metric, or gate will be retuned.

## Frozen cohort and model

- Use M1126 control-arm clusters 1–12, disjoint from M1167 clusters 13–24. One eligible Mitsake play view per cluster; clusters 1–6 use the first early view (`bag>=45`), clusters 7–12 the first middle view (`20<=bag<45`). Require exactly 12 views with 6/6 phase balance.
- Use M1165's fixed `lambda=0.262`, 64 common public-rack samples/view, exact same legal-play rank weighting and max-score baseline as M1167. Freeze public views, root actions, and deterministic sample IDs before reading Quackle racks or reply scores.
- Primary metric remains paired per-view absolute error reduction for public-sample expected Quackle reply score. Exact-rack predictions remain secondary.

## Unchanged advance gate

Advance only if rank reduces mean MAE by at least **1.0 point**, the paired cluster-bootstrap 95% CI lower bound is **>0**, public prediction difference is at least 1 point in **3 or more views**, and neither phase has negative mean error improvement. Report integrity checks and runtime. Any failure means no integration and no strength claim.

This measures immediate reply-score prediction on 12 development views only. No production/default changes, matches, or seeds.
