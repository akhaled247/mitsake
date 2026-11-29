# M831 preregistration: exact blank-count stratification of common racks

**Date:** 2026-11-22. **Family:** Compute allocation and sampling. **Tier:** synthetic estimator mechanism diagnostic. No engine integration, Scrabble strength, or promotion inference.

## Hypothesis

M827's linear rack-feature controls reduced synthetic ranking error but worsened error on M828 reachable roots; M830's Pareto support changed no selected action. M831 tests a different mechanism: condition hidden-rack sampling on the number of blanks in the opponent rack, then combine conditional action-value means using exact hypergeometric class probabilities. This is nonparametric with respect to action response: it can exactly account for arbitrary between-blank-count shifts without fitting action coefficients.

Hypothesis: at a fixed budget of 64 common opponent-rack worlds, exact blank-count stratification reduces best-vs-runner action-contrast estimation error and simple regret when action values vary by blank count, while staying within the frozen robustness margin in a null family.

Falsifier: aligned-family contrast-error reduction is below 15%, its paired bootstrap regret-gain interval includes zero, null or misspecified-family regret penalty exceeds 0.02, or estimator bias exceeds 0.02. A failed result closes this blank-count partition/allocation for the tested budget; do not tune on the registered seed.

## Frozen design

- Use the standard English 100-tile distribution and seven-tile opponent racks sampled without replacement. Define strata by exact physical blank count `h ∈ {0,1,2}`; omit strata with zero probability. Compute `p_h = C(B,h) C(N-B,7-h) / C(N,7)` exactly from the bag's blank count `B` and nonblank count `N-B`.
- **Control:** 64 IID uniform rack worlds and raw common-world means for 12 actions.
- **Treatment:** exactly 64 rack worlds. Allocate at least one to each nonempty stratum, then assign remaining counts by largest-remainder rounding of `64*p_h`. Within each stratum sample uniformly without replacement from that stratum's tile multiset. Estimate each action value as `sum_h p_h * mean_h(action)`. Use the same rack world for all 12 actions. No fitted controls, adaptive tuning, or extra outcomes.
- Generate 5,000 paired replicates in each of three fixed synthetic families using seed 83101; paired bootstrap 2,000 replicates with seed 83102. Use action means `[0.50,0.30,0.22,0.16,0.10,0.04,0.00,-0.05,-0.10,-0.15,-0.20,-0.25]`. Make per-action family coefficients independent Uniform[-4,4], fixed within a replicate.
  - **blank-aligned:** action-specific value response to the rack's blank count with coefficients Uniform[-4,4], plus independent Normal(0,2) noise.
  - **null:** no blank-count response; same noise.
  - **misspecified:** blank-count response plus centered vowel-count-by-blank-count interaction absent from the stratum definition (interaction coefficient Uniform[-2,2]), plus same noise.
- For each arm report exact-generator simple regret, best-vs-runner contrast squared error, per-action centered-value MSE, bias, and selected-optimal rate. Compute exact generating action means by averaging known class-conditional feature means and noise expectation; use common random-number pairing at replicate level. Report means and paired bootstrap 95% intervals.
- Correctness: exact stratum probabilities sum to one; conditional samples have exactly `h` blanks; exact weighted stratum expectations equal brute-force enumeration on a small bag; treatment always uses 64 worlds and every nonempty stratum; repeated frozen seed yields byte-identical output.
- Mechanism gate: blank-aligned contrast MSE reduction >=15%, lower mean regret, and paired 95% interval for regret gain above zero. Robustness: in null and misspecified families, mean regret penalty <=0.02 and its interval upper endpoint <0.05; absolute estimator bias <=0.02 in all families.

## Limits and continuation

This synthetic test isolates categorical conditioning and exact weighting. A pass only authorizes a fresh reachable-root diagnostic with new local states and an independent world reference; it does not imply SearchAgent strength. No M828/M829/M830 state or output is training data. Hard wall cap 300 seconds; on cap, preserve partial output and classify as resource shortfall. Source-freeze before execution; refuse overwrites.

## External transfer

Carpentier and Munos's MC-UCB treats strata as weighted arms and estimates a weighted sum of within-stratum means; with known within-stratum standard deviations, the variance-optimal allocation is proportional to stratum probability times standard deviation. Their adaptive finite-time method uses confidence upper bounds for those deviations. M831 deliberately tests only fixed exact-probability stratification first; adaptive allocation is a separate follow-up if this mechanism passes. See the primary paper and transfer limits in `M-831_research_slate.md`.

## Reproduction

After implementation freeze, run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m831_blank_stratified_sampling.py`. The runner writes one result and a manifest; do not repeat seed 83101 or tune its three families.
