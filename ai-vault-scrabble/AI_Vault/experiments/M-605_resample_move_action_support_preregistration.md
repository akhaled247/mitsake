# M605 preregistration: resample-move rack particles for reply support

**Date:** 2026-11-14. **Class:** fresh-cohort predictive mechanism comparison; no playing-strength inference.

## Motivation and hypothesis

M604's reused-cohort pilot found that both a 64-particle normalized T4 posterior and a 64-rack uniform mixture supported only 42.1% of observed next plays. The log-likelihood interval was uninformative. The main next question is whether particle diversity/transition handling, rather than response temperature, limits action support.

**Hypothesis:** `update_resample_move_rack_posterior` with 64 particles and one Metropolis-Hastings rack proposal per particle will improve predictive action support over the existing 64-particle normalized-softmax filter, under the same 500ms inference budget, by exploring distinct rack hypotheses instead of relying on the current importance-particle update.

## Fresh cohort and integrity

Collect 40 fresh NWL23 games on seeds **20270333–20270372** against pinned Macondo v0.13.9 `SIMMING_BOT` at the fixed 12-second action context. Use the documented EX-182 Mitsake configuration from M569: Rust depth 2, 1200ms rollout cap, 12 candidates, 8 trials, `equity_score_union`, `max_score` reply, legacy utility, one thread. Capture Macondo's post-choice rack telemetry; prohibit search-seat rack telemetry. No replacements; 3,600-second collection cap.

Replay every game before selecting states. Verify contiguous turns, board/score/bag/rack-size transitions, terminal status, tile conservation, actual Macondo rack telemetry, and no Mitsake rack leakage. Use the M569 selector: first state per game after at least five search-seat plays, bag >=25, preceding Macondo turn a play, and preceding search-seat action a 1–6 tile play. After that search-seat action, target the next Macondo play. Require >=30 target plays before calculating likelihoods.

## Frozen predictive comparison

At the eligible search-seat state, compare:

1. **Control:** `update_rack_posterior`, normalized T4, 64 particles, batch size 64, deadline-aware 500ms cap.
2. **Treatment:** `update_resample_move_rack_posterior`, T4, 64 particles, one proposal per particle, 500ms inference budget.
3. **Reference:** 64 uniform unseen-rack draws, seeded per game/state.

For every method, condition its rack ensemble on the known search-seat refill draw before predicting the next Macondo action. Freeze all rack ensembles and prediction metadata before exposing target actions to the scorer. Score the target action by integrating the exact all-legal `softmax(static_equity/4)` probability across rack hypotheses. Include operational uniform fallbacks; report method-specific update/fallback rates, ESS, elapsed inference, and target-action support. Exchanges are excluded from the conditional-on-playing likelihood but retained in integrity accounting.

## Gates and analysis

Primary mechanism gate: treatment target-action support >=70% **and** at least +15 percentage points over the paired control, with median inference time <=500ms and no integrity failure. Only if both control and treatment support >=70%, analyze paired target-action log likelihood with 20,000 game-cluster bootstrap replicates, seed 605. Predictive evidence requires treatment-minus-control lower 95% endpoint >+0.05 nats/play. If the CI upper endpoint <=0, reject predictive improvement; otherwise report inconclusive. If support or timing gates fail, likelihood is descriptive only and no superiority claim is allowed.

This is a fresh predictive cohort, not a competitive match panel. Do not tune temperature, proposal count, particles, selector, or thresholds after outcomes. No champion/default change. A positive predictive result still requires a later strength hypothesis and independent competitive evaluation.

## Reproduction and provenance

Freeze the runner, M569 replay/selector code, posterior source, native extension, lexicon, Macondo helper/model/data, seed snapshot, and preregistration before collection. Preserve raw panel/turn streams, integrity audit, no-label prediction rows, prediction hash freeze, and results. Reuse M604's two-phase prediction/scoring separation and report all support failures. M604's reused cohort is development evidence only and is not pooled with M605.
