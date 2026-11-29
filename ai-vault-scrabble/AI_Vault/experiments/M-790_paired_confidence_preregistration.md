# M790 preregistration: paired bounded confidence elimination prototype

**Status:** preregistered mechanism-only synthetic experiment. No production changes and no official seeds.

## Hypothesis

If root actions are evaluated on the same independently sampled hidden-rack/draw scenarios, pairwise differences in a declared bounded `{0, 0.5, 1}` decision utility can support valid time-uniform elimination. On clearly separated arms, the method should use materially fewer candidate evaluations than the fixed 12-arm × 64-world schedule. On near-tie arms, it should rarely eliminate a truly optimal action and should conservatively approach the full budget.

This tests only the confidence/elimination mechanism under its mathematical sampling model. It does not establish that Mitsake's two-ply proxy predicts true game wins or that the method improves Scrabble strength.

## Frozen algorithm

- Exactly 12 candidate arms; at most 64 independent scenarios; every active arm is evaluated once on each admitted scenario.
- One scenario returns a reward in `{0, 0.5, 1}` for every arm. Scenarios are independent across time; arm rewards may be dependent within a scenario.
- For each unordered pair, accumulate `D_t = reward_i,t - reward_j,t`, so `D_t ∈ [-1,1]`.
- Use a symmetric discrete-mixture e-process over 65 fixed lambdas `{-8,-7.75,...,8}`, equal prior weight. For a candidate pairwise mean `μ`,
  `E_t(μ) = mean_lambda exp(lambda * (sum(D)-t*μ) - lambda^2*t/2)`.
  The `lambda^2/2` term is Hoeffding's mgf bound for range length 2. Let `Q=12*11/2=66`; the pair confidence set is `{μ ∈ [-1,1] : E_t(μ) < Q/0.01}`. Ville's inequality and a union bound give a 99% simultaneous, time-uniform coverage target over the fixed pair family, assuming independent bounded scenarios.
- After each complete scenario, eliminate candidate `j` only if some active candidate `i` has the lower pairwise confidence bound for `mean(i)-mean(j)` strictly above zero. Complete the admitted scenario for every active arm before elimination. Stop at one survivor or after 64 scenarios; at the cap, return the surviving arm with highest sample mean and record whether that choice had a separating certificate.
- The comparator expends exactly 768 candidate evaluations. Treatment work is the sum of active arms evaluated per scenario. No parameter tuning after observing the simulation results.

## Synthetic distributions and test procedure

Use 5,000 independent replicates per scenario family with PRNG seed 79001. Each replicate has a shared uniform latent variable `U_t`; arm `i` maps `U_t` to a three-outcome reward with draw probability 0.10 and target mean `p_i`, using win probability `p_i-0.05` and loss probability `0.95-p_i`. This creates common-random-number correlation while preserving the declared arm means.

1. **Separated family:** means `[0.90, 0.70, 0.64, 0.60, 0.56, 0.52, 0.48, 0.44, 0.40, 0.36, 0.32, 0.28]`.
2. **Near-tie family:** means `[0.70, 0.69, 0.66, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30]`.
3. **Exact-tie family:** arms 0 and 1 both have mean 0.70; remaining means are `[0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30, 0.26]`. This probes arbitrary winner selection without a unique best arm.

Record candidate-evaluation count, scenarios used, survivor count, certification rate, best-arm elimination events, and final selected-arm simple regret. Compute a one-sided exact binomial 95% upper bound for the frequency of eliminating a uniquely optimal arm in the separated and near-tie families. Exact ties are reported separately and are not counted as a false elimination if at least one optimal arm survives.

## Advancement / falsification

- Mechanism correctness passes only if deterministic boundary fixtures keep the confidence set inside `[-1,1]`, include the true mean at all checked looks, never eliminate both members of a pair, and stop only after a complete shared scenario.
- Reject this implementation as practically unpromising if the separated family fails to reduce mean candidate evaluations by at least 15% versus 768, or if the one-sided 95% upper bound on false elimination exceeds 1.5% in either uniquely best family.
- If work is saved but selection regret is material, classify as a utility/decision failure, not a confidence-coverage failure. If the fixed cap often leaves no certificate but its chosen action has low regret, record that distinction.
- No change to the frozen formula or thresholds after seeing output. A failed mechanism can motivate a separately preregistered CS family, but not a tuned rerun on this same synthetic seed.

## Reproduction and scope

From repository root, run `python ai-vault-scrabble/AI_Vault/experiments/m790_paired_cs_calibration.py`. The script writes one result artifact next to itself and refuses to overwrite it. This is Tier 1/2 diagnostic work only. A separate source/utility audit and new preregistration are required before any official seed or competitive panel. The M780 empirical win-probability objective comparison is prior evidence; this study does not revisit or retune that objective.

