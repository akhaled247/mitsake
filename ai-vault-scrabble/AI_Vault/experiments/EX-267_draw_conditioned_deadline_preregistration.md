# EX-267 preregistration - draw-conditioned racks with hard decision deadline

**Date:** 2026-11-04. **Survey:** [M-285](M-285_anytime_smc_deadline_survey.md). **Status:** seeds registered first; frozen before implementation/panel. **Promotion:** none; EX-182 remains the sole formal court.

## Hypothesis

The EX-259 draw-conditioned rack model's positive but uncertain comparative result will replicate against uniform rack sampling when inference and rollout work are jointly enforced under a hard 6,000ms Mitsake decision deadline.

## Arms

Both arms use Rust against NWL23 `macondo-simming`, depth 2, 12 candidates, 64 requested trials, `equity_score_union`, spread objective, max-score replies, legacy transition/utility, uniform total root allocation, exact endgame threshold 6, and the score-sacrifice guard. Both use one total decision deadline of 6,000ms from start of inference/search to return of a move.

Treatment enables the existing `draw_conditioned_observed_play` opponent rack model with exactly 128 particles, the existing EX-222 likelihood and temperature, the existing proposal and systematic resampling, and a 3,500ms inference ceiling. Measure the elapsed inference time and give the depth-2 search only the remainder of the shared 6,000ms decision deadline. Uniform sampling is the matched control; it uses the same hard deadline wrapper with the full time available to search.

No particle-count, temperature, likelihood, allocator, bingo-threat, Gumbel, or evaluator tuning is allowed from these seeds. This is a fresh-seed replication of EX-259 plus deadline accounting, not a promotion test.

## Registered panels and gates

| Panel | Seeds | Rule |
|---|---|---|
| Treatment screen | 20265621-20265625 | Run first; max 2h |
| Control screen | 20265626-20265630 | Run serially; max 2h |
| Treatment exploration confirm | 20265631-20265650 | Only if both screens complete, treatment is not crushed, and fidelity/deadline gates pass |
| Control exploration confirm | 20265651-20265670 | Paired with treatment within combined 4h cap |
| Hasty guardrail | 20265671-20265675 | Conditional non-collapse diagnostic after eligible treatment evidence |

Crushed screen: treatment mean <= -40 or score rate <= .15. Stop for any legality/tile-conservation failure, transition mismatch, fewer than 90% complete 128-particle updates among eligible treatment updates, or any hard deadline overrun greater than 100ms beyond measured clock granularity. No confirms after correctness/fidelity/deadline failure or crushed treatment. A five-game screen never clears a rung.

Report per-arm mean spread and 95% CI, score rate, wall time, actual mean/median/p90 total compute, inference time, rollout time, deadline overruns, particle completion/fallback, posterior ESS, cap hits, full/fallback trials, and same-seed replay divergence. Also report treatment-minus-control mean and approximate 95% interval. Replay is diagnostic only; live panel JSON is authoritative. No default adoption or rung promotion from exploration outcomes.

## Quality and implementation gates

Before code/panel, run the repository's required pre-change pytest quality floor. Add focused tests for deadline accounting (including inference time greater than budget, zero remaining rollout time, and timer boundary), legal fallback when the posterior cannot finish, and identical control deadline behavior. Verify Rust/Python budget parity where applicable, build the Rust release extension, run native tests, and run the post-change project quality suite. Do not weaken or skip floors. Run panel/replay serially and do not overlap pytest with Macondo.

If the wrapper cannot guarantee a hard combined deadline or any correctness gate fails, do not run strength panels; consume/retire any started seed blocks, record the failure, and select a new package on fresh seeds. Do not change the preregistration after seeing panel outcomes.

