# M650 amendment: reuse conditioned refill dynamic programming

**Date:** 2026-11-15. Frozen after both earlier M650 runtime pilots failed; no prior local seed is reused. The shared-movegen pilot stopped after seed 65030101/update 1 at 11.913 seconds; seeds 65030102-65030105 are retired unopened.

## Hypothesis

The existing initial persistent-particle proposal recomputes the same multivariate-hypergeometric dynamic-programming table for every particle even though the unseen pool, required played tiles, refill count, and known follow-up draw are identical. Reusing that immutable table across samples can preserve the exact proposal distribution while reducing Tier-1 runtime. This is a source-supported redundancy hypothesis; no profiler attribution or performance benefit is claimed yet.

## Correctness gate

Factor the conditioned draw into a reusable sampler that builds its combinatorial table once and draws multiple refills from it. Compare its event normalizer exactly with `_conditional_hypergeom_draw(..., rng=None)` for several tiny pools/required subsets/follow-up draws; enumerate physical multisets and verify total probability, support, and tile conservation. For fixed `random.Random` seeds, require every sampled multiset to satisfy the same required/follow-up constraints. This change must not alter probabilities or style likelihoods.

## Fresh runtime gate

Only after the exact gate passes, use five new local reachable NWL23 seeds **65030201-65030205**, two consecutive observations/seed, 64 particles, two styles `(1.0,1.25)`, equal prior, T6, and the existing 1,200ms per-update cap. Total cap 600 seconds. Require all ten updates valid and invariant-preserving and each <=1,200ms. Stop at the first failure; retire remaining pilot seeds unopened. No Macondo seeds, rack labels, M649 outcomes, or prior local runtime seeds may be used. A pass establishes only local runtime feasibility, not predictive quality or strength.
