# M568 preregistration: independent confirmation of fixed rack-posterior shrinkage

**Date:** 2026-11-13. **Class:** independent held-out belief-quality confirmation; no playing-strength comparison.

## Hypothesis and prior result

M567's fixed 50:50 mixture of T4 posterior composition and uniform unseen composition had a favorable mean Brier difference versus raw T4 (-0.00007190), but the 95% game-bootstrap interval [-0.00020742,+0.00004705] crossed zero on 20 states. M568 tests the same fixed treatment on a larger independent cohort. No pooling or refitting on M567 is allowed for the primary analysis.

## Frozen cohort

- Collect 40 fresh NWL23 games, seeds 20269858-20269897, against pinned Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context.
- Preserve EX-182 settings: Rust depth 2, 1200ms cap, 12 candidates, 8 trials, equity-score union, max-score reply, legacy utility. Use one thread, pinned helper/data/lexicon, post-choice Macondo-rack telemetry, and the pinned opponent version string.
- No retries or replacements; stop at the first Macondo panic or 3,600-second cap.
- Replay each completed game and verify board, scores, bag, rack sizes, terminal state, and hidden-rack isolation. Select the first eligible search-seat state/game using M566/M567 criteria: at least five prior search plays; bag >=25; preceding Macondo turn is a play; preceding Mitsake action is a 1-6 tile play. Require at least 30 eligible states.
- Reconstruct the hidden rack only as an offline label after predictions. If fewer than 30 states, compute no posterior metrics.

## Frozen comparison

At each selected state, infer the normalized T4 static-equity choice posterior with 64 particles, 64-rack batches, and a deadline-aware 500ms cap. Compare raw T4 composition with the fixed treatment `0.5*T4 + 0.5*uniform unseen composition`. Use operational uniform fallback if inference does not update. Also report uniform descriptively.

## Metrics and gates

Primary: paired per-state `Brier(0.5*T4 + 0.5*uniform) - Brier(T4)`, lower is better. Use a 20,000-replicate game bootstrap 95% interval with seed 568. Support shrinkage only if the interval upper bound is below -0.00001. Falsify improvement if its lower bound is >=0; otherwise report inconclusive. Do not pool M567 into the primary result. No strength claim or production change.

This is a larger independent confirmation of the fixed M567 candidate, not an opportunity to search other blend weights. Keep the seed block, state selector, model, metric, threshold, and analysis unchanged after preregistration.
