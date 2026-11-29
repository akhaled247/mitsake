# M833 amendment 02: retire the first cohort after an estimator API stop

**Before any comparative estimator outcome was computed.** Attempt 02 executed the native value batch for its first root but failed before constructing fixed/adaptive estimates because the runner referenced a nonexistent M831 helper. The matrix was not inspected or persisted. Retire the full 8330101-8330200 seed frame, captured positions, and all world/evaluator streams; do not rerun or reuse them.

Repair by implementing the exact hypergeometric weighted within-stratum estimator in the M833 runner. Capture a fresh six-root cohort from diagnostic seeds 8330201-8330300. The active-positive-strata amendment, M832 allocator, 64-world budgets, three replicates, 256-world held-out reference, metrics, gates, resource bounds, and no-strength interpretation remain unchanged. Freeze the new runner and sources before fresh capture.
