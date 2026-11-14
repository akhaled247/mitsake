# M566 preregistration: calibrated choice-likelihood rack posterior

**Date:** 2026-11-13. **Class:** held-out belief-quality diagnostic; no playing-strength comparison.

## Hypothesis and prior evidence

M565 independently confirmed that `softmax(static_equity/4)` predicts Macondo v0.13.9 SIMMING_BOT plays better than `softmax(score/8)` at a 12-second context. Mitsake's current normalized static-equity rack-choice likelihood uses temperature 3.0 and a 64-particle, 500ms inference budget. M530's separate rack-composition study found temperature 6 no better than uniform, with a very small Brier disadvantage, so action likelihood does not automatically imply useful rack inference.

M566 tests a specific new mechanism: use the action-model-calibrated temperature 4.0 in the existing normalized choice-likelihood posterior and assess hidden-rack composition directly. The falsifiable prediction is that temperature 4 reduces rack-composition Brier score versus current temperature 3 under the same particles, random proposal stream, and time budget.

## Frozen collection and state selection

- Collect 20 fresh NWL23 games, seeds 20269818-20269837, against pinned Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context. Use EX-182 Mitsake settings, one thread, post-choice Macondo-rack telemetry, pinned data/helper, and `EX043_OPPONENT_VERSION=v0.13.9+NWL23.kwg+cgp-bot`. No retries/replacements; stop at the first Macondo panic or 3,600-second cap.
- Reconstruct each game from its seed and turn board deltas. Verify scores, bag, rack sizes, board, and terminal state at every transition. The replayed hidden rack is an offline label only and is read after predictions are generated.
- Select the first eligible search-seat decision per game where: at least five prior search plays occurred; the bag has at least 25 tiles; the immediately preceding turn is a Macondo play; and Mitsake's immediately preceding action was a play using 1-6 tiles. No replacements. Require at least 15 selected states.

## Frozen posterior comparison

At each selected state, call `update_rack_posterior` twice with identical previous public view, prior Mitsake move, current public view, 64-particle budget, normalized all-legal-move softmax, 64-rack batch, and 500ms deadline-aware cap. Use the same per-state PRNG seed for both calls; vary only temperature:

- Current control: temperature 3.0.
- Calibrated treatment: temperature 4.0.

Also score the repository's uniform unseen-tile composition baseline. If a posterior call falls back, use its operational fallback distribution (uniform) and report the fallback. Brier score is the mean squared error over the 27 tile types between predicted and actual hidden-rack composition proportions.

## Primary metric and gates

Primary: paired per-state `Brier(T4) - Brier(T3)`, one state per game; lower is better. Report the mean difference and a 20,000-replicate game-cluster bootstrap 95% interval (seed 566).

Support the calibrated update only if the **upper** interval bound is below **-0.00001**. Falsify improvement if the lower bound is >=0. Otherwise report inconclusive. Compare T4 to uniform descriptively; do not promote based on action likelihood alone.

Integrity requires at least 15 selected states, exact game replay, one eligible state per game, no rack leakage into selection or prediction, same proposal seed/budget between T3/T4, all pre-run hashes matching, and valid terminal score/settlement accounting. If the minimum is missed, compute no posterior metrics.

This evaluates rack-belief quality only for the declared Macondo policy/budget and selected position distribution. No production parameter, strength, champion, or promotion changes follow. A positive result would motivate a separate equal-compute action-value diagnostic; it is not proof of stronger play.
