# M691 preregistration amendment 02: stage gate and discrete calibration metric

**Date:** 2026-11-16. **Timing:** Before synthetic generator or outcome rows were implemented.

Add a development-to-heldout gate and operationalize the preregistered discrete-law posterior calibration check. The development split advances only if (a) mean scenario-vector reduction versus the fixed 128-vector uniform baseline is at least 20%, (b) VOC-minus-uniform mean regret is at most +0.25 points, and (c) no synthetic law has mean regret delta above +0.5. Failure retires heldout unopened. These are the same thresholds already preregistered for heldout; no criterion is relaxed.

For the skewed bounded-discrete law, compute the posterior probability of each arm being optimal from 4,096 draws from the final Gaussian posterior, then report the multiclass Brier score against the known unique best arm. Treat Brier >0.50 as evidence that this Gaussian posterior is materially miscalibrated in the discrete regime and reject the current policy, regardless of aggregate regret. This calibration check is separate from the regret/vector-count gates. Fixed seeds and implementation must be frozen before generation. No synthetic outcomes had been generated when amended.
