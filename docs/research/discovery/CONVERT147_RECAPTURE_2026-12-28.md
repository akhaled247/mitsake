# CONVERT-147 immediate-recapture charge after a bingo: local screen (gate failed, closed)

**Tree node:** CONVERT-147 (parent A147); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Transfer F was
exactly 1.0 (candidate coincided with the static top in all 76 snapshots);
policy stage not run; route closed without integration.**

Mechanistic estimator: for bingo actions, charge only the incremental
opponent reply points enabled versus the best-equity eligible non-bingo
reference on identical rival holdings:
`static_equity(a) - incremental_recapture(a)` (zero charge when no eligible
non-bingo reference exists). Transfer snapshots were widened before any
policy outcome (mixed-eligible requirement dropped; it yielded only 4
snapshots in 120 games) and the root band extended to `1384037000`.

Transfer (120 fresh static games `1384037001-1384037120`, 76 snapshots):
mechanistic MSE **584.2760** / MAE **18.4890** vs static-top MSE **584.2760**
/ MAE **18.4890**; F **1.0000** → FAIL >1. Per-row predictions were identical
in 76/76 states: the incremental charge never overturned the static-equity
top at these snapshots, so there was no transferable recapture signal under
the frozen definition. No holdout roots were evaluated, no integration,
parity/clock claim, or default change.

Evidence: `CONVERT147_RECAPTURE_PREREG_2026-12-28.md`,
`CONVERT147_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/convert147_recapture.py`.
