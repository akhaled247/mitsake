# M833 attempt 02: estimator harness API stop

The amended runner captured no new positions because it reused the six positions frozen before values in attempt 01. It completed the native depth-two batch for the first root, then stopped at the estimator stage because the code called `estimate_by_stratum` from M831, where that helper does not exist. No adaptive or fixed estimates, reference-error metrics, action selections, or comparative outcomes were produced or persisted. The computed first-root matrix was not inspected; retire the entire 8330101-8330200 cohort and all implicit world/evaluator streams so no root or values from that batch are reused.

This is an implementation/API failure, not evidence about the hypothesis. Repair the estimator locally, preserve both failed runners and frozen records, preregister a new seed frame, and freeze a versioned implementation before capturing any replacement roots or computing values.
