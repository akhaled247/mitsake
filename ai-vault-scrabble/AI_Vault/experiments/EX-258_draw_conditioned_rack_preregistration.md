# EX-258 preregistration — exact own-draw-conditioned rack proposal

**Registered:** 2026-11-03 after [M-273 survey](M-273_draw_conditioned_rack_proposal_survey.md) and seed registration, before implementation or panel results.  
**Status:** preregistered; exploration only.  
**Promotion court:** frozen EX-182, unchanged.

## Hypothesis

EX-257's chronology-correct target was computationally infeasible with prior-proposed particles plus one exact MH tile swap: only 11/57 updates completed within 4,000 ms, and its unique rack count fell after rejuvenation. The known own refill draw is an observed constraint on the hidden old rack. Sampling the exact old-rack multiset distribution conditioned jointly on the observed play tiles and that own draw should remove zero-own-draw particles and all MH proposals, allowing 128 full particles under a smaller inference ceiling. Weighting only by the unchanged action likelihood is the exact importance correction for this proposal.

## One intervention

Add `search_opponent_rack_model=draw_conditioned_observed_play` as a separate opt-in model.

For unseen multiset `U`, old opponent rack `R`, played multiset `P`, and observed own refill multiset `A`, draw `R` with probability proportional to:

`product_t C(U_t, R_t) * product_t C(U_t - R_t, A_t)`

subject to `P ⊆ R`, rack size, and physical inventory constraints. This is the exact joint physical mass of the rack deal and known own draw, conditioned on `P` being present. Use the existing dynamic-programming `_conditional_hypergeom_draw(..., required=P, followup_draw=A)` to sample it. Score each sample with only the unchanged EX-222 action likelihood at temperature `6.0`, systematically resample 128 particles, then sample the opponent refill from `U-R-A` and produce the current rack. No MCMC, persistent history, likelihood tuning, hard choice filter, or win-probability objective.

Use a maximum 3,000 ms inference sub-budget. Subtract measured inference time from the 6,000 ms total depth-2 decision cap. The target court otherwise uses Rust, NWL23, `macondo-simming`, depth 2, 12 candidates, 64 trials, `equity_score_union`, uniform allocation, max-score reply, legacy rollout utility/transition, exact-endgame threshold 6, and the existing score-sacrifice guard.

## Frozen exploration courts

**Treatment screen:** seeds `20265101–20265105`; 5 games, maximum 2h; 6,000 ms/decision and 64 trials; add `--search-opponent-rack-model draw_conditioned_observed_play`.

**Matched control screen:** seeds `20265106–20265110`; same Rust depth-2 court, 6,000 ms/decision, 64 trials, uniform opponent rack model. Run only after treatment screen passes correctness/fidelity and is not clearly harmful.

**Exploration confirms:** treatment `20265111–20265130` and control `20265131–20265150`, each 20 games, combined maximum 4h; only after both screens complete and treatment meets the continuation gates. These are discovery comparisons at matched exploration compute, not promotion evidence.

**Guardrail:** treatment vs `macondo-hasty-cgp` on `20265151–20265155`, diagnostic only, after substantive implementation and only if treatment continues.

## Correctness and fidelity gates

- Baseline full pytest is green (478 passed, 1 skipped on 2026-11-03 before implementation). After implementation, pass focused correctness tests and full pytest before any panel. Rust release tests and `maturin develop --release` are required if Rust changes. Preserve all quality floors; no concurrent panel/tests.
- Exhaustively enumerate tiny unseen bags with duplicates/blanks. Compare the dynamic-program proposal distribution against exact rack deal × own draw probabilities conditional on `P`; verify its importance correction is exactly the fixed action likelihood up to a constant. Verify both draw orders, public-only inputs, support, and physical tile conservation through opponent refill.
- Screen fidelity passes only if at least 90% of eligible observed-play updates produce exactly 128 valid current-rack particles before 3,000 ms, with no invalid transition and no hidden rack access. Record zero-support updates separately.
- Report actual total per-decision compute and cap behavior. If the screen exceeds 6,000 ms mean compute substantially, disclose the compute-for-strength cost and do not present the panel as budget-compliant.

## Continuation and analysis rules

- Stop treatment on any correctness failure or if the completed five-game screen has mean spread `<= -40` or score rate `<= .15`; five games never clear the rung.
- Continue to matched control only if correctness/fidelity passes and treatment is not clearly harmful. Continue to the 20-game arms only after both screens, within the combined four-hour cap. Report treatment-control spread difference with approximate Welch 95% CI.
- For each completed panel report mean spread and 95% CI, score rate, wall time, actual compute, opponent compute/timeout, cap hits, update/particle counts, ESS, inference duration, zero-support reasons, and 3–5 timeline loss patterns. Include exact commands, JSON, timeline replays, and dirty/clean HEAD status.
- Exploration evidence cannot clear rung 13. Any candidate for adoption must first be locked and tested on new seeds under the official EX-182 confirm; clear only at mean spread `>= +8` and 95% CI lower `> 0`.

## Provenance

Original exact multiset sampler applying evidence-conditioned importance proposals described by Doucet, de Freitas, Murphy, and Russell, [*Rao-Blackwellised Particle Filtering for Dynamic Bayesian Networks*](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa12/optreadings/DoucetdeFreitasMurphyRussell_RaoBlackwellizedParticleFilters.pdf). No external source code or data tables are copied.
