# M829 disposition: Pareto support harness stopped before outcomes

**Date:** 2026-11-22. **Family:** Root candidate generation and action support. **Status:** infrastructure failure; hypothesis untested.

The focused M744 candidate-pool tests passed (28 tests), M829 preregistration and implementation were frozen, and the one-shot collector captured all six fresh local NWL23 roots in seeds 8290101-8290108. It then stopped on the first root before sampling worlds or calling the native depth-two value evaluator.

The harness compared different support sizes: the shared `common.root_context` helper returns the first 12 actions for M736 parity, while the full `equity_score_union` Python selector returns the unique union (15 actions on the first root). The support-order/cardinality integrity check correctly stopped the run. No rollout values, action choices, Macondo calls, or strength result exist. Treat this as a runner defect, not support-mechanism evidence.

Retire the full local seed frame 8290101-8290200 and captured states; do not resume this run or open a partial outcome analysis. M829 artifacts preserve the preregistration, source freeze, fresh public cohort, and pre-evaluation failure. Add an explicit full-support cardinality/parity preflight before any outcome data in the corrected experiment. A new preregistration and fresh frame are required. Champion/defaults unchanged.
