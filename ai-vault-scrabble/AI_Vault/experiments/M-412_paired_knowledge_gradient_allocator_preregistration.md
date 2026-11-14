# M-412 preregistration — paired knowledge-gradient allocation

## Hypothesis and source transfer

M-386/M-385 found fixed-budget paired-sequential selection can reduce holdout regret in some position cohorts; M-410/M-411 showed that result varies across small phase samples and does not justify a phase switch. Fixed sequential halving allocates by rank stage and ignores uncertainty/candidate-specific evaluation value.

**H1:** an uncertainty-driven paired allocator that chooses each next candidate-world comparison by approximate expected terminal decision value will lower independent-holdout regret than fixed paired sequential allocation at the same 96 candidate evaluations.

This adapts the knowledge-gradient principle: select the next measurement with the greatest expected increase in terminal selection value. The original knowledge-gradient result assumes independent normal populations and common known variance; related work treats correlated beliefs. Mitsake's rack-conditioned returns are not known-normal and common-world observations induce dependence. M-412 therefore uses a transparent normal approximation to paired candidate-minus-baseline returns as a heuristic, makes no confidence or optimality claim, and evaluates the final choice on independent holdout worlds. Sources: Frazier, Powell & Dayanik, [“A Knowledge-Gradient Policy for Sequential Information Collection”](https://epubs.siam.org/doi/10.1137/070693424), SIAM J. Control Optim. 2011, DOI 10.1137/070693424; Frazier, Powell & Dayanik, [“The Knowledge-Gradient Policy for Correlated Normal Beliefs”](https://pubsonline.informs.org/doi/10.1287/ijoc.1080.0314), INFORMS J. Comput. 2009, DOI 10.1287/ijoc.1080.0314. No source code will be copied.

## Frozen data and arms

- Use the exact 30 public roots from M-411: ten M-386 observation games, one root/game in each preregistered early (bag >=46), middle (21–45), and late (1–10) band. This is a reused development cohort, selected without outcomes. No seed/state substitutions.
- Use the top 12 legal Rust/Python-order-matched candidates from the frozen M-411 root context.
- Compare independent uniform, paired uniform, paired sequential (M-386 schedule), and paired knowledge-gradient (PKG). Each method receives exactly 96 native depth-two candidate-world evaluations. Score all choices on the same 128 independently seeded shared holdout rack worlds/root. Discovery and holdout streams must be disjoint.

## PKG algorithm, frozen

1. Draw two independent public-consistent opponent-rack worlds. Evaluate all 12 candidates on both shared worlds (24 action evaluations). Form each challenger (j=1,…,11)'s paired differences (d_j=V_j-V_0) against ranked candidate 0, sharing rack world and inner rollout seed within each pair.
2. Estimate one common paired-observation variance by pooling the 11 sample variances from these two initial differences; floor it at 1 point². Hold that variance fixed for the remaining allocation. Use a diffuse normal prior (flat-mean limit) for each challenger mean.
3. Until 96 total candidate evaluations are consumed, choose one challenger comparison. For challenger j with n paired observations and sample mean μ_j, approximate the next posterior-mean standard deviation as σ/sqrt(n(n+1)). Let b_j=max(0, max of all other current challenger means). Its sampling score is the expected terminal maximum b_j + E[(next posterior mean - b_j)+], computed with the normal expected-improvement formula. The omitted subtraction of the current best mean is constant across candidate queries. Select the highest score; ties go to lower candidate rank. Draw a fresh public rack world, evaluate candidate 0 and j with the same world and rollout seed, and update that paired difference. The remaining 72 evaluations are exactly 36 paired queries.
4. Return the candidate with the greatest final paired-difference mean, including candidate 0 at value 0; ties go to lower candidate rank. No early elimination or stopping.

## Metrics and decision rule

Primary contrast: PKG minus paired-sequential mean holdout regret across 30 roots. Resample ten game seeds as clusters, retaining all three phase roots per sampled game; 10,000 bootstrap replicates, seed 4120001. Report phase-stratified contrasts, paired-uniform and independent-uniform controls, oracle matches, exact calls, allocation counts, and runtime.

Mechanism follow-up gate: mean PKG-minus-paired-sequential regret <= -1.0 point and cluster-bootstrap 95% upper endpoint <0, with exact budgets, zero candidate/holdout errors, and no root exceeding 180 seconds. A pass authorizes only a fresh-position diagnostic replication, not strength testing. Otherwise reject this PKG configuration and investigate a different allocation family. No tuning on these roots.

## Limits and provenance

All 30 roots reuse M-411 public games and are discovery data. No game outcomes, spreads, or opponent hidden racks enter. This is conditional move-identification evidence, not competitive strength. Freeze preregistration, runner, M-411 root selector/evaluator, native extension, M-386 trace/audit and NWL23 lexicon before evaluation. Preserve M-380/M-407 no-go results and EX-182. No defaults/champion changes.
