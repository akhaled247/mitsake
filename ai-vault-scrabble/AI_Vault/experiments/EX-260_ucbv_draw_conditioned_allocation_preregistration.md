# EX-260 preregistration — UCB-V allocation over draw-conditioned racks

**Registered:** 2026-11-03 after M-274 and EX-259 disposition, with all seed blocks registered before preregistration or implementation.  
**Status:** preregistered; exploration only.  
**Promotion court:** frozen EX-182, unchanged.

## Hypothesis and primary intervention

Given the EX-259 draw-conditioned rack model, some root moves have much more variable depth-2 outcomes than others because sampled opponent racks can enable high-scoring replies. UCB-V root allocation may spend more of a fixed rollout budget on uncertain candidates and less on stable, inferior candidates than uniform allocation, improving the move selected under the same compute allowance.

The single primary intervention is UCB-V allocation of root depth-2 trials. The matched control uses `uniform_total`, which distributes the same fixed trial budget in stable round-robin order. The draw-conditioned rack model, candidate cap, trial count, decision cap, evaluation, and all other search kwargs are identical between treatment and control. This experiment tests allocation conditional on the EX-259 belief model; it does not re-test the belief model against uniform racks.

## Frozen treatment and control court

| Setting | Treatment | Matched control |
|---|---|---|
| Engine / lexicon | Rust / NWL23 | Rust / NWL23 |
| Opponent | `macondo-simming` | `macondo-simming` |
| Depth / configured cap | 2 / 5,000ms rollout cap; 6,000ms maximum total decision allowance | same |
| Candidate pool | `equity_score_union`, truncate to top 12 ranked root candidates | same top-12 candidate cap |
| Requested trials | 48 | 48 |
| Root allocator | UCB-V (`ucbv_root`) | `uniform_total` |
| Opponent rack model | `draw_conditioned_observed_play`, 128 particles, fixed EX-222 likelihood at temperature 6.0, 3,500ms inference ceiling, measured inference charged against rollout cap | same |
| Reply / utility / transition | max-score reply / legacy / legacy | same |
| Objective / endgame | spread / exact threshold 6 | same |
| Candidate score-safety guard | enabled | enabled |

For UCB-V, reserve two initial rollouts for each candidate, or distribute the full budget evenly if fewer than 12 candidates are present. Allocate remaining trials sequentially to the candidate with maximum `mean + sqrt(2 * sample_variance * ln(T) / n) + 3 * ln(T) / n`, with `T=48` and rewards mapped to `[0,1]` by clipping the raw utility to `[-512,512]`. Final candidate ranking continues to use the raw mean trial value. The `uniform_total` control assigns the 48 trials in stable round-robin order. Explicitly enforce at most 12 roots and at most 48 total trials in both arms. No coefficient, normalization range, or allocation rule may be retuned after outcomes are observed.

## Registered seeds and run order

- Treatment screen: `20265211–20265215`, five games, vs `macondo-simming`, maximum two hours.
- Matched-control screen: `20265216–20265220`, five games, same compute court, maximum two hours; run only if treatment passes its fidelity gate and is not crushed.
- Treatment exploration confirm: `20265221–20265240`, 20 games.
- Matched-control exploration confirm: `20265241–20265260`, 20 games.
- Hasty guardrail: `20265261–20265265`, five games, diagnostic after both confirms if treatment is not clearly harmful.
- Treatment and control confirms run serially within a combined four-hour wall-time cap. A timed-out panel consumes its entire registered block. No replacement seeds or partial-panel strength inference.

## Correctness, fidelity, and quality gates

Before any panel, run focused tests for the UCB-V index (known means/variances and deterministic allocation), root truncation, minimum initial visits, total visit cap, stable tie handling, and raw-mean final selection. Run Rust/Python parity where applicable, `maturin develop --release`, Rust release tests, and the required full Python quality gate. Do not run pytest and a Macondo panel concurrently. Keep all existing tests and quality floors intact.

Treatment and control each require at least 90% of eligible observed-play transitions to complete all 128 draw-conditioned particles within 3,500ms, with exact tile conservation and zero invalid transitions. Report mean Mitsake compute per decision, posterior time, effective caps, cap-hit fraction, actual opponent compute/timeouts if exposed by the harness, panel wall time, and all strength metrics. If measured mean decision compute exceeds 6,000ms, report it as over-budget; it is not a clean within-budget comparison.

## Continuation and decision rules

After a complete treatment screen, stop on a correctness/fidelity failure, mean spread `<= -40`, or score rate `<= .15`. Do not run matched control after a failed treatment gate. If treatment passes and control completes, continue both arms only if treatment is not clearly harmful. A five-game screen never clears a rung. Report each arm's mean spread with a 95% CI and score rate, plus treatment-minus-control spread and its approximate Welch 95% CI.

The package is exploration-only. Ambiguous or negative exploration evidence means no promotion and a new mechanism or a separately preregistered fresh-seed exploration attempt. Any official rung-13 attempt must lock the package before testing and use the unchanged EX-182 court; clear rung 13 only at mean spread `>= +8` with 95% CI lower bound `> 0`.

## Provenance

UCB-V is transferred from Audibert, Munos, and Szepesvári, [*Exploration–exploitation trade-off using variance estimates in multi-armed bandits*](https://sites.ualberta.ca/~szepesva/papers/ucbtuned-journal.pdf). The implementation is an independent Rust adaptation. No source code or data tables are copied.
