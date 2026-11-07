# EX-276 — bingo-aware empirical WDL root selection

**Status:** preregistered, discovery-only. **Rung:** 13, `macondo-simming`. **Date:** 2026-11-06.

## Hypothesis and intervention

EX-275's direct empirical win-rate ranking was directionally positive but failed its confirm compute-match gate; its live logs and EX-234 show that candidate-specific opponent bingo opportunities are important but rare in uniform rack samples. EX-276 tests one coherent package: combine board-conditioned bingo/non-bingo opponent-rack strata with empirical WDL root ranking. Balanced stratum draws should expose each candidate to bingo-capable and non-bingo racks, while exact hypergeometric post-stratification restores the natural probability of each class.

Treatment uses `depth2_rack_sampling=board_bingo_stratified` and `depth2_objective=empirical_win_prob`. For each root candidate, estimate the WDL value as:

`p * mean(WDL | bingo-capable rack) + (1 - p) * mean(WDL | non-bingo rack)`

where `p` is the exact board-conditioned hypergeometric bingo-rack mass; WDL is 1/0.5/0 by the sign of `initial_spread + trial_value`. Exact probability ties use mean spread. A missing stratum uses the only supported stratum. The uniform empirical fraction across intentionally balanced samples is forbidden because it is biased. Control uses `depth2_rack_sampling=uniform` and the existing `spread` objective.

This is an integrated package and cannot identify the contribution of either component independently. No EX-223 normal-CDF values or parameters are changed.

## Court and seeds

Both arms use Rust, depth 2, 12 candidates, 64 trials/candidate, `equity_score_union`, serial rollout evaluation, 6,000ms decision cap, uniform root allocation, max-score inner reply, legacy utility/transition, uniform public opponent model, exact endgame threshold 6, and the existing score-sacrifice guard. Treatment and control differ as listed above. Run arms serially.

- Paired 5-game screen: `20266079-20266083`.
- Conditional paired 20-game exploration confirm: `20266084-20266103`.
- Conditional treatment vs `macondo-hasty-cgp` guardrail: `20266104-20266108`.

These blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation. All panels are discovery evidence; rung promotion remains frozen on EX-182.

## Gates

- Run treatment and control screens serially, each within the 2-hour cap. Replay all completed games with identical objective and rack-sampling flags.
- Do not run confirms if either screen is incomplete, treatment is crushed (mean spread `<= -40` or score rate `<= .15`), estimator/support correctness fails, or treatment mean search time differs from control by more than 5%.
- If eligible, run paired treatment/control 20-game confirms within a combined 4-hour cap. Report mean spread with 95% CI for each arm, paired treatment-minus-control mean with 95% paired t CI, score rate, WDL, total wall time, per-decision compute, cap hits, full/fallback trials, stratum support/mass, replay divergence, and loss patterns.
- Run the registered 5-game hasty guardrail only if the treatment screen is complete, not crushed, and compute-matched. The guardrail is non-collapse evidence only.
- Never advance or change defaults from an exploration screen/confirm. An exploration result may motivate a fresh EX-182 adoption preregistration after the package is frozen.

## Correctness and quality checks

Before panel execution, add/fix Rust unit coverage for an exactly enumerable tiny rack pool proving post-stratified WDL equals the full uniform-rack WDL expectation; cover W/D/L tie values and missing-stratum fallback. Verify Python configuration and CLI routing, Rust/Python behavior on fixed candidate fixtures, and a release build. Run focused affected tests and preserve every project quality floor. Do not run a full pytest concurrently with a Macondo panel.

## Provenance

Mechanism-level sources: González Romero et al., *Heuri: A Scrabble Playing Engine Using a Probability-Based Heuristic* (2022; board-conditioned bingo probability), and Silver et al., *Mastering the Game of Go without Human Knowledge* (2017; Monte Carlo outcome statistics for action ranking). See M-306 and Research Index R-48. No external source code, weights, rack tables, or lexicon data are copied.
