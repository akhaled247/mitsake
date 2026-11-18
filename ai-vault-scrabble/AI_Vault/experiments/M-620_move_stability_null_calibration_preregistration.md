# M620 preregistration: null calibration of the move-stability stop rule

**Status:** preregistered before simulation. **Date:** 2026-11-14.
**Primary family:** Compute allocation / metareasoning.
**Question:** Does the existing opt-in `move_stability` stop rule exceed a 5% false-clear rate when all root actions have equal true value?

## Hypothesis and mechanism

The rule repeatedly selects the leading action from the same observations used to test its gap against the runner-up. It checks a nominal 1.96 standard-error threshold after every eligible round. Selection and repeated looks can invalidate the pointwise two-sided 5% interpretation and cause premature stopping even when all arms have identical means.

**H1:** Under at least one preregistered equal-mean bounded return distribution, the source-matched rule will declare a statistically separated leader in more than 5% of runs. Under this global null, that is a false superiority declaration; it is not a wrong-action or game-loss claim because all actions are tied.

## Source and baseline rule

The current `mitsake/scrabble_native/src/search.rs` has `move_stability_leader` and `move_stability_clear_leader`. The loop is fixed to 12 candidates and 64 trials/candidate, sampled in 16 rounds of four trials/candidate, and checks after each completed round. A stop is eligible from round 4; it requires the three most recent recorded leaders to equal the current empirical leader and the leader-runner mean gap to exceed `1.96 * sqrt(sample_var_leader/n + sample_var_runner/n)` using arm-specific sample variances. The rule is opt-in and is not the validated champion default.

## Exact simulation design

- 100,000 independent replicates per distribution, RNG seed `62014001`, generated in deterministic batches.
- 12 arms, 16 rounds, four new observations per arm per round, identical true mean 0 for all arms.
- Distribution A: independent symmetric Rademacher observations, +1/-1 with probability 0.5 each (bounded, mean 0, variance 1).
- Distribution B: independent bounded skew two-point observations, +3 with probability 0.1 and -1/3 with probability 0.9 (mean 0, variance 1).
- At each completed round, recompute means and unbiased sample variances exactly as the Rust rule; select the current maximum-mean arm, append its index to leader history, and apply the source rule. A false stop is any stop; because the true means tie, every selected arm is non-uniquely optimal and the rule's confidence claim is under the global equal-means null.
- Primary endpoint: replicate-level probability of any stop by 16 rounds; report Wilson 95% interval. Also report the stop-round distribution and leader-count descriptors.
- No engine trials, game seeds, root values, or M619 states are used. No implementation/default change.

## Decision criteria

- **Calibration failure supported:** for either distribution, Wilson 95% lower bound of false-superiority-declaration rate is greater than 5%.
- **No material failure found in these laws:** both Wilson 95% upper bounds are <=5%.
- Otherwise: inconclusive. No post-hoc distribution changes, sample schedule changes, or threshold tuning.
- Any future replacement (e.g. a time-uniform confidence sequence) needs a separately preregistered mechanism test and must state its boundedness/conditional-independence assumptions. This result alone does not authorize integration.

## Correctness and reproduction

The script mirrors the source rule and asserts schedule shape, zero-variance behavior, and deterministic repeatability before running simulations. Freeze the script and `search.rs` hashes before the RNG starts. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m620_move_stability_null_calibration.py`. No changes to EX-182, benchmark thresholds, champion registry, or production defaults.

## Correctness amendment after initial run

The initial run produced false-clear rates below 1%, then source-level review found that Rust's `Iterator::max_by` resolves equal means to the last arm, while the initial NumPy prototype used the first. Discrete arms generate ties, so the initial output is **invalidated** and retained only for audit (`M-620_null_calibration_results.json`). The corrected simulator matches Rust's last-on-tie behavior. It will rerun the same preregistered seeds in separate frozen artifacts; because the correction followed outcome inspection, treat the corrected result as exploratory, not independent confirmation. Hypothesis, distributions, schedule, metrics, and thresholds are unchanged. Any apparent calibration failure would require a new preregistered independent replication before being treated as supported.
