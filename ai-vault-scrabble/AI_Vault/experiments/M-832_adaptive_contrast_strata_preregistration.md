# M832 preregistration: adaptive allocation by action-contrast dispersion

**Date:** 2026-11-22. **Family:** Compute allocation and sampling. **Tier:** bounded synthetic estimator diagnostic. No engine integration, reachable-root test, or playing-strength inference.

## Hypothesis and source transfer

M831 fixed blank-count stratification reduced aligned synthetic action-contrast MSE by 13.33%, with positive simple-regret gain and good null robustness, but missed its 15% gate. M832 tests whether allocating more of the same 64 rack worlds to blank-count strata with greater *within-stratum action-contrast dispersion* can improve on M831's fixed proportional allocation.

Carpentier & Munos (NeurIPS 2011) treat known-probability strata as weighted arms; oracle Neyman allocation uses `n_h ∝ p_h σ_h`, and their MC-UCB repeatedly samples the stratum maximizing `p_h/T_h * (s_h + b/sqrt(T_h))` after two initial samples per stratum. M832 transfers this finite-budget allocation shape to a scalar proxy for the vector of centered action values. The cited theorem is not claimed for this multi-action decision objective or this fixed small budget.

## Frozen arms and algorithm

- Use the standard English 100-tile bag, seven-tile racks, and blank-count strata `h ∈ {0,1,2}` with exact hypergeometric probabilities. All action values for a rack share that same rack world.
- Total budget is exactly 64 rack worlds per arm/replicate, each world evaluating all 12 actions.
- **IID control:** 64 uniform without-replacement rack draws and raw action means.
- **M831 fixed control:** fixed minimum-one plus largest-remainder proportional counts `{54,9,1}`, exact stratum-weighted action means.
- **Adaptive treatment:** initialize with two worlds in every nonempty stratum. For each sampled world, center its 12 values by that world's action mean. In stratum `h`, estimate `s_h` as the square root of the average (over actions) of sample variances of the centered values after subtracting each action's within-stratum sample mean. For draws 7 through 64 choose the stratum maximizing `p_h/n_h * (s_h + 4/sqrt(n_h))`; ties choose lower `h`. The bonus constant 4.0 is frozen, in evaluator points, and is an exploration heuristic rather than a calibrated confidence bound. Estimate each action by `sum_h p_h * within_stratum_sample_mean_h` using the final adaptive counts. Record possible adaptive allocation bias; do not claim unbiasedness.
- **Oracle Neyman diagnostic:** allocate with knowledge of the generating within-stratum contrast standard deviations, `n_h ∝ p_h σ_h`, with at least two worlds per nonempty stratum and deterministic largest-remainder rounding. This is an unattainable reference/upper bound, not a candidate.
- Action means are `[0.50,0.30,0.22,0.16,0.10,0.04,0.00,-0.05,-0.10,-0.15,-0.20,-0.25]`. Generate 3,000 paired replicates per family with seed `83201`, paired bootstrap 2,000 resamples with seed `83202`. Coefficients are per-action, independent Uniform[-3,3], held fixed within a replicate. Use bounded symmetric residuals `epsilon ∼ Uniform[-sqrt(3),sqrt(3)]`, so residual variance is one and outcomes are bounded.
  - **Heteroscedastic contrast-aligned:** value is action mean plus per-action coefficient times centered blank count plus `σ_h ε`, with frozen `σ_0=0.5, σ_1=2.0, σ_2=10.0`.
  - **Homoscedastic null:** no blank response and `σ_h=2.0` in all strata.
  - **Heteroscedastic common-mode:** a stratum-varying noise term identical across all actions (`σ_h=0.5,5.0,10.0`) plus action-specific residual with constant `σ=0.5`. The allocator's dispersion proxy should ignore common-mode variation because it cancels from centered action contrasts.
- Pair arms by replicate: share coefficient draws and residual random numbers by sample index; rack worlds remain sampled according to each arm's design. Report per-arm stratum counts, regret, selected-optimal rate, best-vs-runner contrast MSE, centered action-value MSE, and bias. Compare adaptive vs fixed as primary; IID and oracle Neyman are secondary.

## Gates and correctness

- Exact blank probabilities sum to one; conditional racks contain the requested blank count; every treatment stratum receives at least two samples; adaptive and oracle counts sum to 64; deterministic tie handling; exact weighted expectation agrees with brute-force enumeration on a small bag; seeded allocator preflight repeats identically.
- **Mechanism gate:** in heteroscedastic contrast-aligned, adaptive reduces best-vs-runner squared error by at least 15% versus M831 fixed allocation, has lower mean regret, and paired bootstrap 95% interval for regret gain above zero.
- **Robustness:** in both null and common-mode families, adaptive mean regret penalty vs fixed is at most 0.02 and the penalty interval upper endpoint is below 0.05; maximum absolute empirical treatment bias is <=0.02. The common-mode arm additionally reports the adaptive count allocation; any allocation driven toward common-only noise is a diagnostic failure even if aggregate regret passes.
- A gate pass authorizes only a separate fresh-root estimator diagnostic. A failure closes this exact adaptive index/dispersion proxy/budget; do not tune bonus or families on seed 83201.

## Resource and artifact protocol

Freeze preregistration and implementation hashes before the exact sampler preflight and outcome run. Use buffered progress writes, deterministic seeded stream order, no NWL23 assets/cloud services, no official seeds, and a 300-second hard cap. Preserve partial progress on a resource stop; classify it as inconclusive. Refuse artifact overwrites.

## Reproduction

After source freeze, run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m832_adaptive_contrast_strata.py`. This is one synthetic run only; no engine or production-default changes follow from it.
