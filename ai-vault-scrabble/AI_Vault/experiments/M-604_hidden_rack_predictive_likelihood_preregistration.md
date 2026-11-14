# M604 preregistration: hidden-rack predictive reply likelihood

**Date:** 2026-11-14. **Class:** reused-cohort offline predictive pilot; no playing-strength inference.

## Motivation

M565 supports `softmax(static_equity/4)` as a choice model **conditional on the actual rack being known**. It did not test the hidden-rack mixture used inside depth-2 search. M566 found that T4 improved rack-composition Brier over T3 but still trailed the uniform unseen-tile prior. M568 confirmed a 50:50 shrinkage improved on raw T4, while M569's blend-versus-uniform interval crossed zero. M602 then applied the fixed T4 model inside hypothetical depth-2 states and hit its preregistered harm stop. The unresolved causal question is whether public-history rack inference improves the predictive distribution of the next observed action after integrating over hidden racks.

## Frozen cohort and estimand

Use the already completed M569 cohort, seeds 20269898–20269937, only as a **development/pilot** because it was previously used for rack-composition analysis. Verify immutable replay/posterior source hashes against `M-569_implementation_freeze.json` and the turn stream against `M-569_analysis_freeze.json`, following the pre-metric provenance amendment. Reconstruct each complete game and all acting-rack telemetry. For each game, select at most the first eligible observed Macondo play for which a prior search-seat state can produce a rack posterior using only observations available before that Macondo action. The action and actual rack at the target turn are labels, unavailable to the predictor.

Primary paired metric: equal-game-weighted difference in target-action log probability, in nats per play:

`log P(action | public history, T4, posterior rack mixture) - log P(action | public state, T4, uniform unseen-rack mixture)`.

For each predictive state, form the posterior at the preceding search-seat decision, after the prior Macondo action has been observed. Carry its rack particles unchanged through the intervening search-seat move (the opponent does not draw on that turn). Separately draw 64 uniform rack hypotheses without replacement from the same preceding unseen multiset using a fixed per-game/state seed. For every rack hypothesis, enumerate the complete legal plays on the target board and assign `softmax(static_equity/4)` probabilities. The target action has probability zero for hypotheses from which it is not legal. Integrate across rack particles with their frozen weights. Posterior generation is fixed to M569's 64-particle, T4, normalized-softmax, 500ms-budget settings; operational uniform fallback is included. Do not tune temperature, particle count, shrinkage, or selection after seeing target likelihoods.

## Integrity and leakage gates

Replay all 40 terminal games first and verify contiguous turns, board/scores/bag/rack-size transitions, Macondo rack telemetry, tile conservation, and no rack field on search-seat turns. Require at least 30 eligible game clusters before calculating any likelihood metric. The target move/rack can be read only after posterior and uniform predictions are frozen. Exchanges are excluded from the conditional-on-playing likelihood but remain in full replay. No-play states are counted in integrity and excluded from the play-choice metric. Freeze prediction rows and their hashes before revealing target choices to the scoring routine.

## Analysis and decisions

Report number of eligible games/actions, fallback rate, posterior particle ESS/update timing, probability coverage (fraction of targets legal under at least one posterior/uniform rack particle), mean per-game paired difference, and a 20,000-replicate game-cluster bootstrap 95% interval with seed 604.

- Positive support for a new model family requires the lower 95% endpoint > +0.05 nats/play and at least 70% target-action support under the posterior mixture.
- If the interval upper endpoint is <=0, reject this posterior-predictive transfer on this cohort.
- Otherwise classify as inconclusive. In every case, this reused-cohort pilot is not independent confirmation and cannot justify a game panel or default change.

If the pilot passes, preregister an independent fresh Macondo cohort with identical frozen code/configuration before collection. If it fails or is inconclusive, archive that result and do not use M569 data for further temperature/shrinkage tuning.

## Reproduction and provenance

Input turn stream and panel hashes are listed in `M-569_implementation_freeze.json`; the posterior implementation is `mitsake/scrabble_engine/opponent_belief.py`. Preserve M565/M566/M568/M569 reports as the distinct evidence sources. No external code is copied. This experiment evaluates predictive calibration only, not competitive strength.
