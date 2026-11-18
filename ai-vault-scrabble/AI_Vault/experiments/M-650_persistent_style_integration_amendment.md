# M650 amendment: opt-in style weights in persistent rack SMC

**Date:** 2026-11-15. **Frozen before integration implementation.** This amendment supplements the M650 Tier-1 preregistration; it does not change its predictive thresholds or authorize external seed collection.

## Integration rule

Add an opt-in finite style support to `update_persistent_rack_posterior`, leaving all callers and defaults on the existing path when the option is absent. The registered style values are leave coefficients `(1.0, 1.25)` with equal game-start prior and fixed temperature 6. Each `PersistentRackState` carries normalized style log-posterior weights along its hidden rack/bag trajectory. For each observed legal action and rack, compute the normalized all-legal action likelihood under each style; update the style posterior by Bayes' rule and multiply the rack trajectory weight by the marginalized action likelihood. Preserve these conditional style weights through state resampling and action-conditioned refill proposals. Do not refit style support, prior, or temperature.

## Exact full-filter fixture

Use the existing two-observation legal transition fixture in `test_observed_play_posterior.py`, but monkeypatch the action-likelihood evaluator to return the preregistered probabilities by observed event and style:

- First observed play: `(0.75, 0.25)` for coefficients `(1.0, 1.25)`.
- Second observed play after the real without-replacement rack/bag transition: `(0.50, 0.80)`.

The exact conditional style posterior after observation two must be proportional to `(0.5*0.75*0.50, 0.5*0.25*0.80)`, i.e. `(15/23, 8/23)` for every supported rack trajectory under the rack-independent fixture. Verify this against brute-force enumeration, verify marginal particle weights normalize, verify every retained style vector normalizes, and preserve tile/rack invariants. Also run the existing persistent-filter tests unchanged with the style option omitted.

Pass requires all exact style probabilities and total marginal evidence within 1e-12, all invariants, and existing default-path tests passing. Failure stops M650 before external seeds. A correct fixture permits only the next offline runtime/prediction implementation freeze; it does not establish improved rack prediction or strength.
