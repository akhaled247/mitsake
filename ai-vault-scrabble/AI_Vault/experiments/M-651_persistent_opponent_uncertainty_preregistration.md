# M651 preregistration: persistent opponent-model uncertainty

**Status:** preregistered mechanism diagnostic; deterministic fixture only. **Primary family:** Opponent action/reply policy (streak 1). **Secondary family:** Search/decision rule. No external seeds, Macondo games, or strength evaluation in this phase.

## Hypothesis

When reply values depend on an opponent policy that persists across a game, a fixed-prior posterior-predictive root choice can differ from a candidatewise worst-case choice. These are distinct risk criteria: expected value under a frozen model prior versus protection against the least favorable model in the support. A tiny exact fixture can verify the distinction without claiming one criterion is universally superior.

## Treatment and baseline

Implement a small pure decision oracle over a finite payoff matrix whose rows are root actions and columns are fixed opponent models. Compare:

1. **Posterior predictive:** for a fixed, equal prior over the two opponent models, compute each action's expected value and choose the highest-valued action.
2. **Worst case:** compute each action's minimum over the same two-model support, then choose the action with the highest such minimum.

The implementation must match hand-calculated exact outputs for one fixture where both rules agree and one fixture where rectangular switching changes the action. Randomized root policies, if needed by the exact matrix-game oracle, must be solved from a separately verified exhaustive/simplex reference; no heuristic solver is allowed in this phase.

## Expected mechanism and falsification

Prediction: the posterior-predictive and worst-case formulations will yield different choices on the frozen disagreement matrix and the same choice on the control matrix. Falsify the implementation if exact expected/minimum values or choices differ from hand enumeration. Falsify the chosen fixture claim if the fixed matrices do not yield the preregistered divergence and agreement. A successful synthetic fixture establishes only that the risk criteria differ, not that either improves Scrabble play.

## Procedure and resource budget

- Freeze matrices, equations, source, tests, and expected outputs before running.
- Use exact rational arithmetic or integer-scaled utilities; no randomness or seed use.
- Run only focused correctness tests for the new oracle and fixtures.
- Wall cap: 60 seconds; expected runtime below one second.
- No code path is connected to SearchAgent or benchmark defaults.
- If the fixture gate passes, next step is a separate source audit and preregistration for fixed legal Scrabble states. Do not collect match results or alter the model set in this experiment.

## Primary metric and decision

Primary metric is exact agreement with hand-derived values/actions on both frozen matrices. Gate passes only if every value and choice matches. No confidence interval applies to a deterministic exact fixture. Record resource cost and retain negative outcomes. No advancement or production gate is implied.

## Contamination and provenance

M649's five-seed screen is not used to select model weights, matrices, or thresholds. M650 local runtime pilots and all external Macondo seeds are excluded. The external research transfer is Wiesemann, Kuhn, and Rustem, *Distributionally Robust Markov Decision Processes*, NeurIPS 2010, https://proceedings.neurips.cc/paper_files/paper/2010/file/19f3cd308f1455b3fa09a282e0d496f4-Paper.pdf. It treats uncertainty sets over MDP rewards/transitions and does not establish that a finite Scrabble reply-model set is calibrated or useful. No code is copied; attribution only.
