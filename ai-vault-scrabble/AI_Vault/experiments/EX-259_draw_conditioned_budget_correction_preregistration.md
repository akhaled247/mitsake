# EX-259 preregistration — budget-corrected draw-conditioned filter

**Registered:** 2026-11-03 after EX-258 disposition and fresh seed registration, before implementation correction or panel.  
**Status:** preregistered; exploration only.  
**Promotion court:** frozen EX-182, unchanged.

## Reason for a separate pass

EX-258 was crushed (mean −65.2, 95% CI −127.0 to −3.4), but its implementation violated its registered compute court: the draw-conditioned posterior's measured inference time was not subtracted from the rollout cap. Effective rollout cap stayed at 6,000ms, so mean total compute reached 7,701ms/decision. It also returned all 128 particles on only 42/49 eligible updates (85.7%) against a 90% fidelity gate. This pass is limited to correcting the known budget wiring and granting a bounded 3,500ms inference ceiling to complete the registered 128-particle target. It uses fresh seeds and makes no adoption or strength claim from EX-258.

## Frozen treatment package

Keep EX-258's exact draw-conditioned proposal unchanged: sample old rack `R` proportional to `product_t C(U_t,R_t) * product_t C(U_t-R_t,A_t)`, conditioned on public played multiset `P`; weight only with the fixed EX-222 public-action likelihood at temperature `6.0`; systematic-resample; draw the opponent refill from the physical residual bag. No MCMC, persistent history, choice filter, likelihood retune, or search-objective change.

Fix `SearchAgent.choose()` so for `draw_conditioned_observed_play` it subtracts measured posterior milliseconds from the configured 6,000ms rollout cap, just as the EX-257 resample-move model intends. Set the maximum inference budget to 3,500ms. Keep 128 particles, 12 candidates, 64 trials, `equity_score_union`, uniform allocation, max-score reply, legacy rollout utility/transition, exact-endgame threshold 6, score-sacrifice guard, and Rust depth 2.

## Courts and registered seeds

- **Treatment screen:** `20265156–20265160`, 5 games, maximum 2h, vs `macondo-simming`.
- **Matched-control screen:** `20265161–20265165`, 5 games, same 6,000ms/64-trial court with uniform racks; only if treatment passes fidelity and is not crushed.
- **Exploration confirms:** treatment `20265166–20265185`, control `20265186–20265205`, 20 games each and combined maximum 4h; only after both screens and continuation gates.
- **Guardrail:** treatment vs `macondo-hasty-cgp` on `20265206–20265210`, diagnostic after substantive change and only if treatment continues.

The registered seed table records these reservations before implementation.

## Gates

- The pre-correction full suite was green (480 passed, 1 skipped). Run focused tests and the full Python suite after the correction and before any panel; do not overlap tests and panels. The correction is Python-only, so Rust release test and maturin build are not rerun unless Rust files change.
- Add a SearchAgent budget-wiring regression test: for this model, decision cap becomes `max(0, configured_cap - measured_inference_ms)` during `_choose_impl` and restores in `finally`; uniform and unrelated models retain their existing behavior.
- Treatment screen fidelity requires at least 90% of eligible observed-play updates to return exactly 128 valid current-rack particles within 3,500ms, with exact tile conservation and zero invalid transitions.
- Report mean actual Mitsake compute per decision, inference time, effective rollout caps, cap-hit rate, opponent compute/timeouts, mean spread and 95% CI, and score rate. A materially over-budget result is not a budget-compliant comparison.
- Stop after a full treatment screen if mean spread `<= -40` or score rate `<= .15`, or on any correctness/fidelity failure. Do not run the control or confirms after a failed gate. A five-game screen never clears a rung.

## Decision rules

If fidelity passes and treatment is not crushed, run the independent matched-control screen. Continue to exploration confirms only if treatment is not clearly harmful and both screens are complete; report treatment-minus-control spread difference with approximate Welch 95% CI. Exploration results are discovery evidence only. A promotion candidate must be locked and tested on new EX-182 confirm seeds; rung 13 clears only at mean spread `>= +8` and 95% CI lower `> 0`.

## Provenance

The draw proposal remains the original EX-258 application of evidence-conditioned importance sampling from Doucet et al., [*Rao-Blackwellised Particle Filtering for Dynamic Bayesian Networks*](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa12/optreadings/DoucetdeFreitasMurphyRussell_RaoBlackwellizedParticleFilters.pdf). EX-259 changes budget accounting and its inference deadline only; no source code or data tables are copied.
