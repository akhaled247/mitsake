# M1278 closeout: paired depth1/depth2 gap feasibility

**Disposition: CLOSED / MULTI-FIDELITY ESTIMATOR REJECTED.** Across eight frozen public views, each with six production roots and 96 fresh paired worlds, the median per-view pairwise depth1/depth2 action-gap correlation was **0.314**. The median variance of the deep-minus-cheap gap correction was **0.902×** the depth2 gap variance, leaving little variance reduction. Depth2 cost **2.22×** depth1 per root/world (8.17 ms vs 3.69 ms).

At the preregistered equal budget, mean selected-root regret against the separate 32-world depth2 reference was **2.370 points** for pure depth1, **2.945** for pure depth2, and **3.445** for fixed-beta=1 multi-fidelity. The multi-fidelity estimate did not improve over pure depth2; the registered feasibility gate failed. The unexpectedly lower pure-depth1 regret is descriptive and likely reflects that the reference itself is a noisy 32-world depth2 estimate; it is not evidence that depth1 is stronger.

World roles were frozen as 32 calibration, 32 estimator, and 32 independent reference worlds per view. Aggregate metrics were independently reproduced exactly from the raw JSON. Limitations: only eight reused root fixtures, a small empirical reference, and bootstrap resampling cannot add new world information. This does not support production changes or a strength claim.

Runner: `mitsake/scripts/m1278_multifidelity_gap_covariance.py`; preregistration: `M1278_multifidelity_gap_covariance_preregistration.md`; raw paired values and per-root timings: `M1278_multifidelity_gap_covariance.json`.
