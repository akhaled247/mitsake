# M697 preregistration amendment 06: exact zero-likelihood support contraction

**Date:** 2026-11-17. **Timing:** after the retry-1 hard-latency failure was archived and before evaluating the new implementation or using new seeds.

## Hypothesis and mechanism

Before calculating expensive native action probabilities, retain only physical rack hypotheses containing every physical tile used by the observed play (letter tile versus blank identity included). Every removed rack has exactly zero probability for that observed action under both registered policies. Renormalizing prior mass over the retained support multiplies all unnormalized posterior weights by the same constant, so the rack/style posterior and tile-composition prediction must be mathematically unchanged. This is an exact support contraction, not a likelihood approximation.

Prediction: on controlled positions with nontrivial played-tile requirements, the retained rack count and native likelihood runtime will be lower than full-support evaluation, while action likelihoods and posterior outputs match full enumeration to numerical tolerance 1e-12. Falsify equivalence if any removed rack has nonzero native likelihood or any posterior marginal differs by more than 1e-12. Tier 2 runtime evidence is diagnostic; it does not alter the registered 2,000ms hard / 1,200ms 90% limits.

Attempt 0 seed blocks **6970201-6970700** and **6971001-6971500**, and retry-1 blocks **6972001-6972500** and **6973001-6973500**, are fully retired. Do not inspect/reuse their private labels or tune on their partial predictions. If the Tier 1 exact-support parity and independent-fixture runtime gate pass, assign fresh retry-2 frames: development **6974001-6974500**, heldout **6975001-6975500**. Preserve the original exact quotas, source-state selection, policies, prior, Brier metric, bootstrap, coverage gates, and latency thresholds. Freeze all retry-2 inputs before invoking any retry-2 seed. A retry-2 feasibility failure retires both complete retry-2 blocks.
