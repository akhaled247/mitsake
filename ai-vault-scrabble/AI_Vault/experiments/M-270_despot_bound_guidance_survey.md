# M-270 survey — bound-guided policy expansion for EX-255

## Evidence from EX-254

EX-254's DESPOT-lite treatment reached its registered fidelity gate and had a +45.6 mean-spread difference over the matched-budget spread control, but the approximate 95% CI was −64.9 to +156.1. Its 6,000 ms confirm cap-hit fraction was 0.5763, with only 68 depth-1 fallbacks, compared with 0.6466 and 36,303 fallbacks in control. The sampled observation policy was active on nearly every treatment decision, but the current fixed traversal still often reached the clock. Do not tune the fixed branch penalty (2.0) or requested scenario count (64) on EX-254 seeds.

## Mechanism from the DESPOT paper

The original DESPOT work describes an anytime approximation that keeps upper and lower bounds on policy value, expands action branches with promising upper bounds, and chooses observation branches by weighted excess uncertainty. A fully observable relaxation supplies an optimistic upper bound; a default policy supplies a feasible lower bound. Branch-and-bound can stop when the remaining bound gap is small or the clock expires. This provides a distinct search-control mechanism from EX-254's fixed-order, one-pass scenario traversal and regularized leaf-policy evaluation.

Primary source: Somani, Ye, Hsu, and Lee, [*DESPOT: Online POMDP Planning with Regularization*, NeurIPS 2013](https://papers.neurips.cc/paper_files/paper/2013/file/c2aee86157b4a40b78132f1e71a9e6f1-Paper.pdf). The paper describes AR-DESPOT as an anytime approximation with upper/lower bounds and branch-and-bound pruning. For the fixed root-policy frontier here, EX-255 will use simultaneous Hoeffding confidence bounds over common sampled scenarios to prioritize candidate policies and stop when no candidate's upper bound exceeds the best completed incumbent's lower bound. This is an adaptation of the bound-guided expansion idea, not a claim to reproduce the full AR-DESPOT solver.

The exploration rule is informed by Audibert, Bubeck, and Munos, [*Best Arm Identification in Multi-Armed Bandits*, COLT 2010](https://www.microsoft.com/en-us/research/publication/best-arm-identification-multi-armed-bandits/), which studies fixed-budget best-arm identification with UCB exploration. Here each root candidate plus its sampled observation policy is an arm, and one complete shared scenario evaluation is a sample. No source code or data tables will be copied.

## EX-255 adaptation

Keep the EX-254 scenario generation, public observation key, static-equity leaf evaluator, 2.0-point branch penalty, 64 requested scenarios, candidate pool, and score-sacrifice guard fixed. Change how policy expansions consume the 6,000 ms cap: treat each root candidate's regularized observation policy as a best-arm-identification candidate; maintain bounded-return Hoeffding lower/upper confidence values from complete common-scenario prefixes; expand the candidate with the greatest upper bound; update the feasible incumbent lower bound after each complete policy; and prune candidates whose upper bound cannot beat that incumbent. At the cap, return the best fully evaluated incumbent; preserve the equity-top fallback if no full policy is complete. Record bounds, gap, expansion order, stop reason, coverage, and completed scenario values.

This is a search-control package, not a branch-penalty or scenario-count retune. Correctness tests will verify confidence-bound math, exact full-coverage behavior, candidate choice against exhaustive bounded toy instances, and legal-incumbent fallback. The conservative payoff bound is fixed before panels; an observed return outside it invalidates the bound path and triggers the safe fallback. Treatment and control will use the same 6,000 ms depth-2 court.

## Risk and provenance

The perfect-information relaxation may be too loose to prune useful work, while the current root action ordering may leave little headroom. Bound maintenance also has cost. A low cap-hit rate is only a mechanism result; strength is judged from the matched treatment/control panel. EX-254 seeds are closed and cannot be reused. The EX-182 promotion court stays frozen.
