# M646: protected-core Pareto fringe with exact paired shortlist comparison

**Date:** 2026-11-15. **Primary family:** Root candidate generation and action support (consecutive-family streak 2). **Secondary family:** Runtime/measurement. **Class:** fresh local NWL23 diagnostic; no competitive-strength claim.

## Hypothesis and exact endpoint reduction

Use the unchanged M643 candidate mechanisms: control is E4+S8; treatment protects the top eight equity actions in control and fills four slots by continuous Pareto non-dominated sorting/crowding over `(score, static_equity, -exposure_penalty)`. The treatment will improve the best sampled immediate-reply utility in its shortlist by at least one point relative to control.

For each state, let `U*` be the best mean utility among all legal actions, `B` the best mean utility in control, and `T` the best mean utility in treatment. The registered regrets are `R_control = U* - B` and `R_treatment = U* - T`. Therefore `R_treatment - R_control = B - T`: the full-action reference cancels exactly. The per-state harm guardrail `R_treatment - R_control <= 10` and the mean-treatment-regret-not-above-control guardrail also depend only on `B-T`. M646 computes this identical paired endpoint directly and makes **no absolute regret or full-action-best-action claim**.

This is a new fresh-seed experiment. M643's one-state partial values and M645 partial timings are not inputs and will not be opened for strategy analysis.

## Cohort and actions

- Generate 64 independent local NWL23 games from seeds **64610001-64610064**, using the M643 frozen state policy: uniformly select among the eight highest static-equity legal plays; retain only the first state/game at or after ply 8 with bag >=10, seven-tile acting rack, and >=40 legal root plays.
- Require at least 24 states from 24 distinct games; target all 64. If fewer than 24 qualify, stop before opponent-rack sampling and do not relax/replace seeds.
- Store public board, acting rack, public unseen multiset, opponent rack size, game/ply/scores, and legal root-action identities only. No opponent rack or bag order.
- Candidate construction is frozen to M643. For each state, draw eight seven-tile opponent racks without replacement from the public unseen multiset using per-state streams derived from root **64620001**. Use identical worlds for both arms and each action.
- Evaluate only the distinct action union of control and treatment. Since treatment preserves eight of control's twelve actions and adds four, the union has at most 16 actions/state. For each action/world, `U = root_score - max_opponent_static_equity` using complete legal opponent reply generation. Cache the value once and reuse it in both arms.

## Metrics and gates

- Per-state primary value is `D = best_control_mean_U - best_treatment_mean_U`, exactly equal to registered `treatment_regret - control_regret` under common full-action reference. Positive/negative direction and units are unchanged.
- Average equally by game. Use 20,000 whole-game bootstrap resamples with seed **64650001**.
- Mechanism pass: mean `D <= -1.0` point and game-cluster bootstrap 95% upper endpoint `<0`.
- Preserve the registered comparative guardrails: no treatment action-set over 12; mean treatment regret not above control (equivalent to mean D<=0); no state's treatment regret more than 10 points above control (equivalent to every D<=10). Report no absolute regret because the full-action optimum is not evaluated.
- Correctness requires treatment protected core/top-equity action, unique legal actions, exact legal identity validation, shared world identity across arms, deterministic repeat values, and explicit verification that computed D equals a direct synthetic calculation of the two regret expressions for fixture values.
- A pass is diagnostic only and can justify a new fresh-seed competitive screen with compute-matched search. No strategy strength, production/default, champion, rung, or Macondo-ladder inference.

## Resources and source transfer

Hard cap is 1,800 seconds for collection, oracle, and analysis. Upper bound is 64 states × 16 distinct actions × 8 worlds = 8,192 reply evaluations, a 98.4% reduction from M643's 516,016 full-action evaluations. Freeze sources, cohort, selector, and analysis before rack-world values. At first invariant failure or cap, stop and preserve partial data; no retries, replacements, pooling, or mid-run looks.

The source transfer is algebraic cancellation of a common control variate/reference term; no third-party code is copied. Use new implementation and seed roots. Do not reopen or modify M643/M645 artifacts.
