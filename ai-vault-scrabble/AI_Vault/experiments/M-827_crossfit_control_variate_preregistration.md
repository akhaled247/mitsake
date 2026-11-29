# M827 preregistration: cross-fitted multivariate control variates

**Status:** frozen synthetic mechanism diagnostic. No engine changes, official seeds, game data, or strength claims.

## Hypothesis

With common random rack scenarios across root actions, action-specific linear response to rack composition creates a predictable component in each action's rollout values. A multivariate control-variate estimator whose coefficients are fit on an independent scenario fold and applied only to the other fold will reduce fixed-budget root-value estimation error compared with raw scenario means, while remaining unbiased. It should outperform the EX-271 fixed rack-point coefficient in the registered aligned family and avoid a material regret penalty when controls carry no information.

This is a synthetic test of estimator behavior, not evidence that Scrabble rollout values have this covariance structure.

## Frozen algorithm and arms

- Twelve actions and 64 independent scenarios per replicate. The same scenario vector is evaluated for every action (common random numbers).
- Each scenario samples seven tiles without replacement from a fixed **synthetic** 100-tile bag: 42 vowels worth 1 point each, 2 zero-point blanks, 40 low-point consonants (20 worth 1, 12 worth 2, 8 worth 3), and 16 high-point consonants (4 worth 4, 4 worth 5, 4 worth 6, 2 worth 8, 2 worth 10). Use centered, standardized controls: opponent-rack face points, vowel count, blank count, and high-point-consonant count. Compute exact means and standard deviations from the finite-population hypergeometric moments, not from sampled worlds.
- Split scenario indices into the first and second 32. Fit each action's coefficient vector on one fold by centered ridge least squares with fixed ridge penalty 1.0 on standardized features. Apply it only to the other fold, reverse roles, and average the two held-out corrected means. Do not use evaluation-fold outcomes to estimate its coefficients. No feature or coefficient tuning.
- **Control:** raw 64-scenario sample mean per action.
- **Historical-mechanism ablation:** common-rack fixed coefficient `Y + rack_points - E[rack_points]` (EX-271's fixed `beta=-1`). It is expected to cancel identically across actions when worlds are paired; verify this invariant and do not treat it as the M827 treatment.
- **Treatment:** the frozen cross-fitted four-feature estimator above.

## Synthetic families and procedure

- PRNG seed `82701`; 5,000 independent replicates per family; fixed 12-action mean vector `[0.50, 0.30, 0.22, 0.16, 0.10, 0.04, 0.00, -0.05, -0.10, -0.15, -0.20, -0.25]`.
- For each replicate, generate each action/feature coefficient independently from Uniform[-4,4], and hold it fixed over all 64 worlds; interaction coefficients use Uniform[-2,2]. Generate all random quantities from the same seeded `random.Random` stream in fixed replicate/family/action/feature/scenario order.
- `aligned`: action-specific linear response to the four rack controls plus independent Normal(0, 2) residual noise.
- `null`: no control-feature response plus the same residual noise.
- `interaction`: action-specific linear response plus a centered vowel-by-blank interaction not present in the control vector plus the same residual noise. This probes misspecification.
- For every replicate, calculate the exact generating action means; record each arm's best-action simple regret, best-vs-runner estimate squared error, per-action mean-squared estimation error, estimator bias, and whether the selected action is optimal. Compare arms on identical scenarios. Report family means and paired bootstrap 95% intervals over replicate IDs using 2,000 resamples and bootstrap PRNG seed `82702`.

## Gates and falsifiers

- Formula/integrity: all finite-bag feature means match enumeration; the two cross-fitted estimates use disjoint outcome folds; paired fixed-coefficient ablation selects exactly the raw control's action on every replicate; deterministically repeated seed produces byte-identical JSON.
- Mechanism gate: in `aligned`, treatment reduces best-vs-runner squared error by at least 15% versus raw and has lower mean simple regret; paired bootstrap 95% interval for the regret reduction must be above zero.
- Robustness gate: in both `null` and `interaction`, treatment's mean simple regret may not exceed raw by more than 0.02 points; the upper endpoint of the paired bootstrap interval for that penalty must be below 0.05 points. Absolute empirical estimator bias must be <=0.02 points in all families.
- If any correctness or robustness gate fails, reject this estimator form. If safety passes but the aligned mechanism gate fails, do not proceed to native integration. No retuning on seed 82701 and no strength inference.

## Limits and continuation

The outcome generator is deliberately transparent and controlled. Even a pass only supports testing the estimator on fresh reachable Mitsake positions with an independent high-sample reference. It does not authorize changing SearchAgent defaults, a Macondo panel, or champion promotion. Source and feature definitions are independent implementation; no external code or data are copied.

The run has a hard 300-second wall cap. A cap stop is a resource stop, not an algorithm result; the one-shot seed remains retired and the source freeze/result artifacts must preserve the partial state.

Reproduce from the repository root: `python ai-vault-scrabble/AI_Vault/experiments/m827_crossfit_control_variate.py`. It writes `M-827_crossfit_control_variate_results.json` once and refuses to overwrite it.

