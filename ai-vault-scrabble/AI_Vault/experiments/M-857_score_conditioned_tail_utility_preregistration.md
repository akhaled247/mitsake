# M857 preregistration: score-conditioned tail utility

**Status:** preregistered, Tier 1 seed-free synthetic mechanism test. **Primary family:** Evaluation, utility, and learned value/policy models. **Family streak:** first Evaluation experiment after the Search-family streak of two (M853/M855; M854 was a protocol repair). **No game data, seeds, Macondo, NWL23 files, or production settings are used.**

## Hypothesis and mechanism

Given finite equally weighted terminal-spread outcomes for each root action, a score-conditioned tail objective will select a policy with the intended risk attitude: when the public predecision score margin is nonnegative, maximize the mean of the worst 25% of outcomes; when behind, maximize the mean of the best 25%. Use fractional mass at the quantile boundary. This is distinct from expected spread and empirical win/loss utility: it operates on a declared tail of the full spread distribution, while switching tail direction by the observed score state.

This is a mechanism claim only. It does not claim that score margin alone is a sufficient state for optimal risk preference, that the chosen action improves win rate or tournament spread, or that a Scrabble rollout distribution is calibrated.

## Preregistered finite fixtures

All outcomes are equiprobable point spreads from the acting player's perspective. The fixture vectors are fixed before implementation:

1. **Lead / tail protection:** initial margin `+30`; safe action `[18, 20, 20, 20]`; volatile action `[-10, 30, 30, 30]`. Expected spread selects volatile (mean 20 vs 19.5); lower-tail CVaR at tau=0.25 selects safe (18 vs -10).
2. **Trailing / comeback:** initial margin `-30`; conservative action `[-40, -38, -38, -38]`; comeback action `[-60, -20, -20, 120]`. Expected spread and upper-tail CVaR select comeback (mean 5 vs -38.5; upper-tail values 120 vs -38).
3. **Common-shift null:** add `+7` to every outcome of every action in fixture 1. Each action's CVaR changes by exactly +7 and action ordering must remain unchanged.
4. **Fractional-tail oracle case:** at tau=0.30, use `[−8, −2, 1, 4, 10]`; lower-tail CVaR is `(−8 + 0.5×−2)/1.5 = −6`, upper-tail CVaR is `(10 + 0.5×4)/1.5 = 8`. This uses exactly 1.5 outcome-mass units and catches integer-index/rounding errors.
5. **Tie/duplicate case:** actions A `[0, 0, 4, 8]` and B `[0, 4, 4, 4]` have equal means and equal tau=0.25 lower-tail CVaR (0); stable input order must select A. Duplicated outcomes and ties must remain deterministic.

Expected exact fixture scores and selected actions are generated before candidate execution by an independent reference calculation recorded in the result artifact. The candidate implementation must not import or call that reference function.

## Procedure and resource bound

1. Implement a small pure-Python scorer and selector in a new M857-only module; no production search imports or defaults.
2. Add focused tests for exact sorting/selection semantics, lower and upper tails, fractional mass, duplicate outcomes, deterministic ties, and translation invariance.
3. Review the independent oracle against hand arithmetic and freeze source hashes before executing the registered fixture batch.
4. Run only the frozen finite fixtures once, under a 30-second parent wall limit. No parameter sweep, refit, seed collection, game generation, or post-result threshold changes.

## Metrics and gates

- **Correctness hard gate:** 100% exact agreement with the independent lower/upper discrete-tail oracle on every registered case; no numerical tolerance is needed for the integer fixture inputs.
- **Mechanism gate:** fixture 1 selects safe under lower-tail CVaR while mean selects volatile; fixture 2 selects comeback under upper-tail CVaR; common shift preserves selection and adds exactly seven to each utility; fractional and duplicate cases match exact hand/oracle results.
- **Falsifiers:** any oracle mismatch; no intended reversal in either lead/trail fixture; common-shift ranking change; incorrect fractional boundary handling; nondeterministic tie selection; or any implementation/data/protocol failure.
- **Cost:** report wall time and source/test counts. Performance is not an advancement criterion for this tiny utility primitive.

A pass only demonstrates implementation feasibility on constructed distributions. It authorizes consideration of a *separately preregistered* fresh local position-transfer diagnostic using paired worlds and equal compute, with expected-spread guardrails. It does not authorize integration, competitive play, or strength claims.

## Confounders and limits

The fixtures are deliberately diagnostic and do not estimate how often Scrabble actions exhibit these distributions. Their outcomes do not encode board state, rack quality, opponent policy, or tournament table position. CVaR's tail direction and tau are fixed here; changing them after seeing results is prohibited. A real transfer test must account for sampling noise in tail estimates, use independent held-out scenarios, report mean-spread changes and win/loss outcomes separately, and compare equal computational budgets.

## External source transfer

- Wang, Kallus & Sun, “Near-Minimax-Optimal Risk-Sensitive Reinforcement Learning with CVaR,” ICML/PMLR 2023, https://proceedings.mlr.press/v202/wang23m.html. The paper defines lower-tail return CVaR and studies risk-sensitive planning. M857 transfers only the finite-distribution statistic; it does not import its RL assumptions or claim Scrabble strength.
- The equivalent threshold form `sup_z (z - E[(z-X)^+]/tau)` is useful as an independent formulation; the implementation and test oracle will use separate code paths (sorting versus threshold minimization) to avoid shared bugs.
- No source code or dataset is copied.

## Reproduction and artifact requirements

Record exact commands, interpreter/version, hashes for implementation/tests/oracle, test output, fixture outputs, and wall-clock time in `M-857_source_freeze.json` and `M-857_results.json/.md`. Preserve the source snapshot even on failure. No Git commit is authorized.
