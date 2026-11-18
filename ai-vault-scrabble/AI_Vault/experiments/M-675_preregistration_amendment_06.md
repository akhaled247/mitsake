# M675 preregistration amendment 06: frozen exact runner and dev gate

**Date:** 2026-11-16, before any policy-value comparison.

The registered public-only selection and cohort are frozen in `M-675_cohort_freeze.json`. Add a deterministic two-arm runner and integrity-first analyzer, include both in analysis source freeze v4, and use them only after v4 verification. The runner records exact rational values, per-arm expansion counts, wall time, cap status, and row identity. It runs development first. Heldout invocation is refused until a hash-bound development analysis freeze confirms all selected development fixtures have been processed and the analysis source/configuration is frozen.

No changes to the five-per-split public complexity ranking, outcome definitions, per-fixture expansion/time/RSS caps, minimum three completed heldout roots, or local diagnostic scope. A timeout remains a timeout and is never replaced. The independent heldout dataset may only be opened by the frozen runner after the dev gate artifact exists.
