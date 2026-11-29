# M828 disposition: cross-fitted controls on reachable positions

**Date:** 2026-11-22. **Family:** Compute allocation and sampling. **Status:** completed mechanism diagnostic; registered gate failed. No competitive strength inference.

## Procedure and integrity

The frozen capture found all six roots within the first eight seeds of the 100-seed frame, with two each in low, medium, and high legal-play strata. The evaluator computed 12 legal, parity-matched candidates across 320 common unseen-rack worlds per root. The first 64 worlds were the raw/cross-fit sample, and the independent remaining 256 were the noisy reference. The exhaustive finite-population moment preflight passed. All roots completed under the 75-second per-root and 300-second aggregate caps; total runtime was 100.79 seconds. Full public roots, per-root outcome summaries, source freeze, and hashes are archived beside this disposition.

## Result

The summed centered action-contrast MSE was **41.9642** for raw common-world means and **45.4971** for cross-fitting, an **8.42% increase**. Cross-fitting reduced MSE on 1/6 roots. Reference regret was worse on 1/6 roots; this secondary outcome does not offset the primary failure. The preregistered gate required at least a 10% aggregate MSE reduction and improvement on at least 4/6 roots, and therefore failed.

This falsifies the practical premise for this exact four-feature ridge estimator at 64 worlds with the M736 legal-state depth-two evaluator on this six-root cohort. The synthetic M827 result did not transfer. The reference is finite-sample and the cohort is small, so no broad conclusion follows about all control variates or Scrabble rollout kernels. Do not tune features, penalties, or world counts on these roots, and do not integrate this estimator into SearchAgent.

## Reproduction and continuation

Reproduce artifact integrity by checking `M-828_manifest.json` and the pre-evaluation input hashes in `M-828_source_freeze.json`. The one-shot runner is `m828_real_position_crossfit.py`; do not rerun its seed frame or overwrite the artifacts. Keep the M827 synthetic result as a stepping stone demonstrating that its transparent aligned generator can be learned, not as evidence of real-game value. Next select a materially different candidate family; do not repeat this fixed feature/estimator form.
