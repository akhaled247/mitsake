# M746 preregistration: action-value cost-space world compression

**Date:** 2026-11-20. **Primary family:** Compute allocation, sampling, and metareasoning (streak starts at 1 after Search=2). **Secondary:** root action support and evaluation. **Study class:** synthetic mechanism isolation only; no strength claim.

## Question and falsifiable hypothesis

Can a cheap action-conditioned proxy define a useful cost-space metric for selecting weighted hidden-world representatives, so that a fixed number of expensive continuation evaluations yields lower move-selection regret than uniform world subsampling?

**Hypothesis:** Given equal per-world action-proxy work and equal deep evaluator-call budget, deterministic farthest-first medoids over proxy value vectors, weighted by their assigned cluster sizes, will reduce mean selected-action regret versus uniform sampling on the registered smooth and mixed-noise synthetic strata. The rare-catastrophe stratum is an explicit stress test and may falsify the general claim.

## Frozen treatment and control

- **Action set:** 12 candidates per generated root.
- **World population:** 128 equiprobable worlds; representative budget K=16.
- **Cheap proxy:** one 12-dimensional proxy vector per world, supplied by the frozen generator. Proxy values are standardized per action using the full 128-world proxy mean and standard deviation, with scale floor 1e-9.
- **Treatment:** deterministic farthest-first medoid selection in standardized proxy-vector L1 distance. First medoid is world 0; each next medoid maximizes its minimum L1 distance to selected medoids, ties by lowest world index. Assign every world to its nearest medoid, ties by lowest medoid index. Evaluate exact-payoff values only at the 16 medoids and weight each by cluster size/128.
- **Control:** uniform sample of 16 distinct worlds without replacement using the registered per-case PCG64 stream; evaluate exact payoffs at those worlds and take the unweighted mean.
- Both arms receive exactly 16 x 12 exact-value accesses. The full 128-world exact-payoff matrix is available only to the offline oracle and not to either arm's selector.
- Decision selection: highest estimated mean exact payoff; ties by lowest action index.
- Oracle: highest full-population mean of the exact-payoff matrix; regret is oracle mean minus selected action's full-population mean.

## Tier 1 synthetic suite

Generate 240 independent matrices from PCG64 seed 74601, 80 roots per frozen stratum:

1. **Smooth:** exact payoff equals the proxy entry plus independent Gaussian residual with standard deviation 0.25.
2. **Mixed:** same construction with residual standard deviation 1.0.
3. **Rare catastrophe:** start from the Smooth construction; independently mark each world catastrophic with probability 0.02 and subtract 25 from one uniformly selected action in that world, independent of the proxy.

Each case has 128 worlds and 12 actions. Generate the proxy matrix as independent standard normal values with PCG64 `SeedSequence([74601, case_index, 0])`; generate control sampling independently with `SeedSequence([74601, case_index, 1])`. Exact values follow the stratum rules above. All values are finite and repeated runs must be bit-identical. For each root, compare treatment and control regret with the same matrix. Use 10,000 paired case bootstrap replicates per stratum with PCG64 child streams `SeedSequence([7460101, stratum_index])`. Report mean regret, paired treatment-minus-control regret, percentile 95% interval, proxy/distance operations, exact-value calls, and elapsed time.

## Primary gates and falsification

- Correctness: all generated values finite; medoids unique; assignments cover all 128 worlds; cluster weights sum to one within 1e-12; exact call counts exactly 192/arm/root; deterministic repeat parity.
- Advancement: in both Smooth and Mixed strata, treatment-minus-control mean regret <= -0.25 and the paired bootstrap 95% upper endpoint < 0. The Rare-catastrophe stratum is separately reported and cannot be pooled into advancement.
- Feasibility telemetry: report proxy/distance operation counts and measured synthetic wall time; cap each case at 20 seconds and 1 GiB RSS. Synthetic timing does not model native Scrabble evaluator cost. A fresh Scrabble-root study must separately pass measured proxy-versus-deep cost gates.
- Falsify the general mechanism if either smooth/mixed advancement gate fails, or if rare-catastrophe treatment regret is worse by >=0.5 with a 95% lower endpoint >0. A gate failure is not repaired by changing K, noise levels, or distance metric on this suite.
- If correctness fails, stop immediately and retire all 240 generated cases. If either smooth/mixed regret gate fails, do not proceed to Scrabble feasibility under this hypothesis. No Scrabble data or source seeds are authorized by this Tier 1 result.

## External transfer, data, and authority

The problem-driven cost-space scenario-clustering transfer, original optimization domains, computational assumptions, and limitations are recorded in `M-746_post_disposition_three_family_slate.md`. No external code/data are copied. M415 and M484 are contextual evidence only; their outcomes/roots/seeds are prohibited as data or tuning targets.

No Macondo seed, Scrabble fixture, hidden-rack label, or production position is used. No benchmark, promotion, champion, or default changes. Freeze generator, solver, tests, and analyzer hashes before executing any of the 240 registered cases. A pass permits only a separately preregistered fresh Scrabble feasibility test with independent public roots and heldout worlds.

**Protocol repair:** `M-746_preregistration_amendment01_tier1_assertion.md` records a seed-free test assertion correction made before any registered case execution; no algorithm or criteria changed. A new source freeze is required before rerunning the focused fixture.

**Runner repair:** `M-746_preregistration_amendment02_runner_entrypoint.md` records an import failure before suite execution. The only correction is launching the frozen runner as a Python module from `mitsake/`; no registered case was opened.
