# M677 preregistration: streaming exact rack-action likelihood

**Date:** 2026-11-16. **Class:** runtime/correctness infrastructure diagnostic; it does not advance or reset the substantive family streak. **External data:** none. **Seeds:** fresh local game seeds 6770001–6770020, reserved for one label-blind attempt by this preregistration.

## Hypothesis

For identical boards, candidate racks, observed legal plays, and T6 static-equity softmax, the native streaming softmax reducer produces the same action probabilities and legal-move counts as the materializing full-play reducer, while lowering exact finite-support posterior latency enough to pass M676's unchanged 1,200ms/2,000ms thresholds on representative low-bag states. The causal implementation difference is retaining only a running log-sum-exp and observed-action value during move generation instead of allocating and rescanning a full `ScoredPlacement` list and utility vector for every rack.

The reducer exists in the Rust source but has not been verified on the M676 posterior workload. M676's local seed block and outputs are retired; no M677 source position may be copied from its artifact. No Macondo seed, label, strength, or production inference is in scope.

## Tier 1 parity

On deterministic NWL23 fixtures with multiple legal racks, compare native materializing and streaming results. For every rack require exact legal-move count equality and absolute action-probability difference <=1e-12; require zero-probability behavior for an impossible observed play. Repeat through the exact posterior aggregator and require total-variation distance <=1e-12. Run focused tests before the local seed attempt. Any parity failure stops M677; no local game seeds are spent until Tier 1 passes.

## Tier 2 fresh local workload

- Run 20 complete local `RandomAgent`-vs-`RandomAgent` NWL23 games, seeds 6770001–6770020, one shot, with at most the first eligible public transition per seat/game where the just-observed opponent action is a play and the current bag count is 1–3.
- Derive every candidate old rack solely from the actor's public unseen multiset and the played tiles. Never pass a hidden rack or bag order to either likelihood implementation. Persist only seed/turn IDs, bag count, rack-support size, move counts, likelihood parity statistics, wall times, and nonidentity outcome-free diagnostics.
- At each selected state, evaluate both native action-likelihood reducers on the identical full support and exact posterior. Report materializing and streaming likelihood milliseconds separately. The streaming exact-update call includes candidate generation, probability reduction, Bayesian weighting, refill, and composition aggregation.
- Require at least 20 eligible states, zero parity violations, at least 75% streaming exact-update calls <=1,200ms, and no streaming call >2,000ms. If fewer than 20 states occur, classify cohort infeasible. Any game/runtime failure retires the complete local block; no retry or replacement.
- Freeze implementation/runtime hashes before local collection; no threshold, source-position selection, or timeout changes after the first seed starts.

## Interpretation

A Tier 1+2 pass establishes only that this implementation preserves the frozen likelihood and makes exact finite-support calculation feasible on the sampled local domain. It does not establish Macondo calibration, rack prediction, competitive strength, or a promotion case. A pass allows a new M676 predictive-data preregistration and fresh Macondo seeds; M676's failed runtime result and its labels remain closed. A parity failure is an implementation correctness failure. A parity pass with runtime failure falsifies the proposed reducer as the needed optimization on this workload.

## Source transfer and license

Gordon's GADDAG paper describes deterministic bidirectional lexicon paths for move generation, not softmax aggregation. The transferable operation is independently visible in Mitsake's Rust callback path: fold each yielded legal move into a running log-sum-exp and retain the observed action numerator. Macondo's public overview and Quackle's source are inspected as implementation context only; no code is copied. Record exact repository source hashes and tested extension hash in the local freeze.

Sources: Gordon (1994), https://doi.org/10.1002/spe.4380240205; Macondo overview, https://domino14.github.io/macondo/howitworks.html; Quackle GADDAG implementation, https://github.com/quackle/quackle/blob/master/gaddag.h.
