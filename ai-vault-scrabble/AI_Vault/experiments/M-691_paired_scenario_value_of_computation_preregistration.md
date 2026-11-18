# M691 preregistration: paired-scenario value of computation

**Date:** 2026-11-16  
**Primary family:** Compute allocation, sampling, and metareasoning (same-family follow-up exception; streak advances to 2).  
**Secondary family:** Search control.  
**Status:** preregistered synthetic mechanism experiment; no implementation, positions, or seeds used.

## New evidence and rationale

M690 Tier 1 passed 15/15, but its first fresh public root exceeded the 30-second parent cap before any stage telemetry. Zero of 12 roots completed and no choices, rewards, or reference means were persisted. The fixed procedure required 24 shared exploration rewards and two 128-scenario/action reference batches. This is new direct evidence that fixed work may be unaffordable; it does not identify the slow stage or falsify PSSH/UCB1. M690's pilot cohort is retired and prohibited for M691 tuning.

The post-M690 three-family slate compared (A) dynamic value-of-computation, (B) observation-consistent shallow search, and (C) fresh low-bag rack prediction. Choose A because it directly addresses the measured resource failure while changing the decision mechanism, not a threshold or M690 implementation detail. The family exception is prospective and documented in `M-690_post_disposition_three_family_slate.md`; the hypothesis and criteria below are fixed before implementation.

## Hypothesis

On four-action problems with paired stochastic scenario rewards, selecting the next complete scenario vector and stopping by estimated value of computation (VOC) will achieve lower simple regret than uniform sequential sampling at equal rollout cost, or equivalent regret with fewer scenario vectors. The mechanism is to buy samples only while they are expected to change the final action. This is a synthetic statistical claim only; it does not imply Scrabble strength or validate the Gaussian model for Scrabble rollouts.

## Registered estimator and policy

- A scenario produces one four-dimensional reward vector, so all root actions share the same latent hidden-world draw. Scenario vectors are independent across indices and may have arbitrary within-vector correlation.
- After at least eight common scenario vectors, estimate the 4x4 sample covariance and shrink it as `0.9*S + 0.1*diag(S) + 1e-6*I`.
- Model unknown arm means with a multivariate normal prior `N(0, 100^2 I)` and scenario vectors with a multivariate normal likelihood using the frozen plug-in covariance. Update the posterior analytically.
- Estimate current Bayes simple regret as `E[max_j(mu_j)] - max_j E[mu_j]` using 4,096 deterministic-seed posterior draws.
- Estimate one-step VOC as current Bayes simple regret minus the expected posterior Bayes simple regret after one additional common scenario vector, using 128 posterior-predictive vectors and 512 posterior draws per vector. Clamp only negative Monte Carlo estimates to zero. Choose the next action-vector evaluation as one whole shared scenario; arms are not sampled independently.
- Stop after a minimum of eight vectors when estimated VOC is at most 0.25 spread points per vector, or at the hard cap of 128 vectors. Recommend the arm with highest posterior mean, ties by stable arm index. No policy-specific threshold fitting is allowed on heldout synthetic laws.

## Synthetic experiment

Implement a deterministic generator with four preregistered law families: (1) independent Gaussian rewards with a clear best arm; (2) close means with positively correlated common shocks; (3) one high-variance suboptimal arm; and (4) skewed bounded discrete outcomes with common scenario dependence. Generate 500 independent replicates/law for development and 1,000/law for heldout, all with fixed seeds committed in the result artifact before execution. Algorithms: VOC policy above, uniform sequential sampling with the same 8-vector minimum and 128-vector maximum, and fixed-24-vector sampling as a descriptive reference. Evaluate simple regret against each law's exact known means and number of scenario vectors; compute paired replicate-bootstrap 95% intervals (10,000 resamples, fixed bootstrap seed).

Primary synthetic gate: on heldout laws, VOC's paired mean regret must be no worse than uniform by more than 0.25 spread points, and it must reduce the mean scenario vectors by at least 20%; its 95% CI for the vector-count reduction must exclude zero. If the regret noninferiority condition fails or any law's mean regret worsens by more than 0.5, reject the current policy. If intervals cross a gate, classify as inconclusive. The fixed-24 arm is descriptive and cannot replace the registered primary comparator.

## Falsification and limits

Reject the mechanism if the synthetic heldout gate fails, posterior probabilities are miscalibrated on the preregistered discrete law, or results depend on the prior/covariance shrinkage in the already fixed model. A synthetic pass authorizes only a fresh, label-blind Scrabble feasibility pilot after implementation/native freeze; it is not evidence of decision quality on game positions. Any Scrabble stage timing and reference-quality comparison requires a new preregistration, fresh local seeds, a 30-second/root cap, and an independent confirmation split. No M690 seed/root reuse, no current production changes, no Macondo seeds, and no champion/default/EX-182 change.

## External source and transfer

Sezener & Dayan, *Static and Dynamic Values of Computation in MCTS*, UAI 2020, https://proceedings.mlr.press/v124/sezener20a.html. The paper estimates computation value from its impact on the eventual action and evaluates static and dynamic allocation in tree search. Transfer: use expected reduction in Bayes simple regret as the value assigned to one more paired scenario vector. Difference/assumption: this M691 pilot has a four-arm Gaussian posterior approximation and paired hidden-world rewards; the paper's results do not validate this posterior or stopping threshold for Scrabble. No source code is copied. Smallest useful test is the registered synthetic known-mean experiment above.

Garivier & Kaufmann, *Optimal Best Arm Identification with Fixed Confidence*, COLT 2016, https://proceedings.mlr.press/v49/garivier16a.html. Mechanism: track information-efficient allocations with a Chernoff stopping rule under a fixed-confidence model. Transfer is limited to explicit stopping and sample efficiency; M691 does not claim their fixed-confidence guarantees because its plug-in Gaussian posterior and VOC estimate are approximate.
