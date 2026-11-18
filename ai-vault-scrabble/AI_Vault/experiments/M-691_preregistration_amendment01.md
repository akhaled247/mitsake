# M691 preregistration amendment 01: bounded Monte Carlo estimator cost

**Date:** 2026-11-16. **Timing:** Before implementation, synthetic outcome generation, or parameter inspection.

The preregistration's literal 4,096 posterior draws and 128 x 512 predictive update draws per decision step would impose excessive host work across 6,000 synthetic replicates. Preserve the registered estimator, Gaussian model, shrinkage, priors, 0.25-point stopping threshold, caps, sample laws, replicates, metrics, and gates; change only fixed Monte Carlo integration counts:

- Current Bayes simple-regret estimate: 1,024 posterior draws (instead of 4,096).
- One-step VOC: 32 posterior-predictive scenario vectors and 128 posterior draws per vector (instead of 128 and 512).

Every estimate uses deterministic streams derived from `(replicate_seed, scenario_count, estimator_stage)`. Do not increase draw counts or tune thresholds after seeing development or heldout outcomes. The smaller integrals increase Monte Carlo noise; this makes the synthetic calibration and heldout decision-regret gates essential. No outcomes or code had been generated when this amendment was written.
