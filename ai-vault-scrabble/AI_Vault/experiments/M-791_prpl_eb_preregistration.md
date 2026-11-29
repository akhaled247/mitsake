# M791 preregistration: predictable plug-in empirical-Bernstein paired elimination

**Status:** preregistered synthetic mechanism experiment. No production edits and no official seeds.

## Claim and causal mechanism

The M790 fixed-mixture Hoeffding confidence sequence was valid by construction but too wide to save work at a 64-scenario horizon. For paired bounded outcomes, a predictable plug-in empirical-Bernstein confidence sequence should shrink faster when paired differences have low empirical variance, allowing earlier elimination on separated roots while retaining time-uniform false-elimination control.

This tests only the allocation/certification mechanism under independent scenarios with bounded rewards and common random numbers. It does not validate the two-ply win-probability proxy, prove the engine's scenarios are conditionally independent, or establish Scrabble strength.

## Frozen treatment

- 12 arms, max 64 independent shared scenarios, common latent uniform draw, same three-outcome reward mapping and arm means as M790.
- For each unordered arm pair, let `D` be reward difference in `[-1,1]`, and transform `X=(D+1)/2` in `[0,1]`.
- Allocate familywise `alpha=0.01` across 66 pairs, so each two-sided pair CS uses `alpha_pair=0.01/66`.
- For each pair and look `t`, use the Waudby-Smith–Ramdas predictable plug-in empirical-Bernstein CS. Before observation `X_t`, set `mu_hat_(t-1)=(1/2 + sum_{s<t} X_s)/t`; set `var_hat_(t-1)=(1/4 + sum_{s<t}(X_s-mu_hat_s)^2)/t`, where `mu_hat_s=(1/2+sum_{r<=s}X_r)/(s+1)`. Set `lambda_t=min(1/2, sqrt(2*log(2/alpha_pair)/(var_hat_(t-1)*t*log(1+t))))`.
- Set `v_t=4*(X_t-mu_hat_(t-1))^2`, `psi(lambda)=(-log(1-lambda)-lambda)/4`. The look-t interval is the weighted mean `sum(lambda_s*X_s)/sum(lambda_s)` plus/minus `[log(2/alpha_pair)+sum(v_s*psi(lambda_s))]/sum(lambda_s)`. Intersect with all prior intervals and `[0,1]`, then map to `D` scale by `2*x-1`.
- Eliminate arm `j` only when some still-active `i` has the pairwise lower confidence bound for `mean(i)-mean(j)` strictly above zero. Complete the shared scenario for every active arm before elimination. Preserve the empirical leader if numerical/interval behavior would otherwise eliminate all arms. Stop at one arm or 64 scenarios; if unresolved at cap, choose the surviving arm with highest sample mean.
- Baseline is exactly 12×64=768 arm evaluations. Treatment work counts each active-arm evaluation. M790's result is historical context only, not a tuning sample; the registered family definitions are reused to isolate the confidence-sequence mechanism, but all random outcomes use fresh seed 79101.

## Source and assumptions

Waudby-Smith & Ramdas, “Estimating means of bounded random variables by betting,” *JRSSB* 86(1), 2024, DOI https://doi.org/10.1093/jrsssb/qkad009; primary PDF https://par.nsf.gov/servlets/purl/10379214. Theorem 2 and equation (15) give the predictable plug-in empirical-Bernstein CS and rate. Validity assumes conditionally mean-`mu` observations in `[0,1]` and predictable rates in `(0,1)`. Pairwise common-scenario differences satisfy this only if the scenario sequence is independent (or otherwise conditionally mean-stationary); within-scenario arm dependence is allowed. Bonferroni across the fixed 66 unordered pairs gives a simultaneous target. No source code is copied.

## Frozen synthetic evaluation

- 5,000 replicates per family; Python PRNG seed 79101; process families in this fixed order: separated, near_tie, exact_tie.
- Same arm means and common-latent three-outcome reward generator as M790. Each run compares treatment work, certification, survivor count, and simple regret; count false elimination of the unique optimum in the first two families. For exact ties, a run is erroneous only if every optimal arm is eliminated.
- Report one-sided exact binomial 95% upper bound for false-best elimination, and compare treatment candidate evaluations to the fixed 768 baseline. Also report M790's fixed-mixture work as historical context only.
- Correctness fixtures check predictable-rate timing, `0 < lambda <= 0.5`, interval containment/clipping, pair orientation symmetry, nonempty survivor set, and that no elimination occurs before a completed shared scenario. The implementation must also test the formula on constant, alternating-extreme, and interior bounded streams against the defining equations.

## Gates and falsification

Mechanism safety gate: no false-best eliminations in the 5,000 separated or near-tie replicates, and the exact one-sided 95% upper bound must be at most 0.001; exact-tie family must retain at least one optimal arm in all replicates. Any violation rejects the implementation or its assumed calibration; no post hoc correction on these cases.

Practical gate: separated-family mean candidate evaluations must be at most 85% of 768, with mean simple regret no greater than 0.005. If safety passes but this work gate fails, reject this fixed 64-scenario PrPl-EB allocation as not practically promising. If work passes but regret/safety fails, classify as unsafe decision allocation. No strength inference or official seed reservation is permitted from this synthetic study.

## Reproduction

From repository root: `python ai-vault-scrabble/AI_Vault/experiments/m791_prpl_eb_calibration.py`. It writes `M-791_prpl_eb_calibration.json` once and refuses to overwrite. No thresholds, formula, family, or seed may be changed after execution.
