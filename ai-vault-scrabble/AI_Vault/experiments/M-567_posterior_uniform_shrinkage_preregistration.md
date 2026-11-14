# M567 preregistration: shrink posterior composition toward uniform

**Date:** 2026-11-13. **Class:** fresh held-out belief-quality diagnostic; no playing-strength comparison.

## Hypothesis

M566 found that the normalized static-equity choice-likelihood posterior at temperature 4 improved composition Brier over current temperature 3, yet remained worse than uniform. A fixed blend may retain the useful part of the likelihood signal while reducing sampling noise or model misspecification. Test one prespecified blend, with no fitting on M566 or M567 labels.

## Frozen cohort and state selection

- Collect 20 fresh NWL23 games, seeds 20269838-20269857, against pinned Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context. Use EX-182 Mitsake settings, one thread, pinned binaries/data/helper, post-choice Macondo-rack telemetry, and `EX043_OPPONENT_VERSION=v0.13.9+NWL23.kwg+cgp-bot`. No retries or replacements; stop at first Macondo panic or 3,600 seconds.
- Replay from seed and observed board transitions. Verify scores, board, bag, rack sizes, terminal states, and that hidden rack is never exposed to Mitsake. Use the first eligible search-seat state per game under the M566 rule: at least five prior search plays, bag >=25, preceding Macondo turn a play, and preceding Mitsake action a 1-6 tile play. Require at least 15 selected states.
- Reconstruct the hidden rack only as an offline evaluation label after predictions. Compute no posterior metric if fewer than 15 states.

## Frozen comparison

At each selected state, run the existing normalized softmax choice posterior at temperature 4.0 with the same M566 settings: 64 particles, 64-rack batches, deadline-aware 500ms cap. Define tile-type composition distributions over all 27 tile types, with each rack normalized by its size. Compare:

- Control: raw T4 posterior composition.
- Treatment: `0.5 * T4 composition + 0.5 * uniform unseen-tile composition`.

The treatment is fixed before seeing M567 labels. Apply operational uniform fallback if inference does not update. Use a common inference seed for each call (only one posterior call is needed). Also report uniform descriptively.

## Metrics and gates

Primary: paired per-state `Brier(blend) - Brier(T4)`; lower is better. Report mean and a 20,000-replicate game bootstrap 95% interval with RNG seed 567. Support shrinkage only if the interval upper bound is below -0.00001. Falsify improvement if its lower bound is >=0; otherwise inconclusive. Report blend vs uniform descriptively. No strength claim or production change.

Integrity requires >=15 eligible states, exact replay, one selected state/game, rack-isolation checks, frozen input hashes, terminal transitions, and no outcome-aware tuning. M566 is not pooled into the confirmatory cohort.

This tests only whether one fixed shrinkage improves composition calibration under this policy/state distribution and compute budget. A favorable Brier result does not establish better move choices or competitive strength.
