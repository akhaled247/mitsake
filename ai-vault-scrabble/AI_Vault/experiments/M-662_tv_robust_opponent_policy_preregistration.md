# M662 preregistration: bounded prior uncertainty for opponent-policy root choice

**Date:** 2026-11-15. **Primary family:** Opponent action/reply policy. **Secondary family:** Evaluation/utility. **Family status:** substantive; advances opponent-policy streak to 1. **Stage:** finite-support algorithm correctness diagnostic only.

## Hypothesis and mechanism

When a root action's payoff depends on which opponent reply model is appropriate, the nominal posterior-predictive choice can be brittle to moderate prior misspecification, while the full worst-case choice can be unnecessarily conservative. For each action, minimize its expected payoff over all probability distributions within total-variation distance `delta=0.10` of one frozen nominal prior over the positive-prior reply-model support; select the action with the largest such lower value.

For a finite payoff vector `u` and nominal distribution `p`, total variation is `TV(p,q)=0.5*sum_i |p_i-q_i|`. The inner minimization must be solved exactly by transporting at most `delta` probability mass from higher-payoff models to lower-payoff models. Zero-prior models are excluded from support. Tie-breaking remains first action in input order. At `delta=0`, values must equal posterior-predictive values; at `delta=1`, values must equal minimum payoff over positive-prior support.

## Baseline and treatment

- Baseline: current `score_root_actions(..., criterion="posterior_predictive")` and `criterion="worst_case"` from M651.
- Treatment: `score_root_actions_tv_robust(..., delta=0.10)`.
- No SearchAgent integration, model-prior fitting, production default change, or Scrabble game data/outcome access.

## Test procedure and fixed budget

1. Focused unit fixtures verify endpoints, the M651 disagreement matrix, tie handling, zero-prior support, invalid inputs, and monotone nonincreasing values as `delta` grows.
2. Independently compare the treatment's per-action values against `scipy.optimize.linprog` over a frozen deterministic corpus of 120 random finite payoff tables. Support sizes are 2-5 models; each table has exactly 6 actions; all priors are positive integer weights normalized by the oracle; payoffs are integers in [-200,200]; radii are `{0, 0.10, 0.25, 0.50, 1}`. RNG seed is 662001. This produces exactly 3,600 (table, radius, action-row) LP comparisons. The LP is the independent numerical oracle; it is not called by production code.
3. Hard cap: 300 seconds for the oracle script. No Macondo seeds are reserved or consumed.

## Metrics, acceptance, and falsification

Primary metric: maximum absolute treatment-versus-LP value error. Correctness passes only if every LP solve succeeds, all 3,600 row values are present, maximum absolute error is at most `1e-7`, endpoint checks pass, and values are monotone within `1e-9`. Any mismatch, invalid simplex behavior, test failure, or timeout falsifies this implementation candidate. The criterion's Scrabble usefulness remains untested even on a pass; no strength inference is authorized.

The radius is fixed before the random matrices and may not be changed after seeing results. Random matrices test the optimizer implementation, not a Scrabble utility distribution. No repeated sampling to obtain a favorable result.

## Compute and reproducibility

Use the project venv's Python and SciPy HiGHS LP backend, one process, fixed RNG seed. Freeze implementation, tests, oracle runner, and this preregistration hashes before running the focused tests or oracle corpus. Expected work is at most 3,600 small LP solves and must finish within the 300s cap. Reproduction command and actual wall time are recorded in the result report. No external seed, test split, Macondo label, or sealed outcome is accessed.

## External source transfer

Iyengar, [Robust Dynamic Programming](https://pubsonline.informs.org/doi/pdf/10.1287/moor.1040.0129), *Mathematics of Operations Research* 30(1), 2005. The paper formulates robust dynamic programming over sets of conditional probability measures. M662 transfers only a finite one-step ambiguity-set optimization. It does not claim that Scrabble's opponent policy is an MDP transition kernel or that a TV radius is calibrated. M649's inconclusive phase-reply game screen and M651's exact toy matrices motivate the question but do not set the radius or establish strength.
