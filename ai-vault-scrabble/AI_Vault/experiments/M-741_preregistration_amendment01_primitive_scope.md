# M741 preregistration amendment 01: primitive Tier1 scope

**Date:** 2026-11-19, before deterministic Scrabble fixture implementation or any rollout-value computation.

The first M741 implementation slice covers only stateless event-key encoding, keyed integer sampling, and deterministic Fisher-Yates shuffling. Its focused tests passed 10/10 in 0.16 seconds. This is a component check, not completion of preregistered Tier1: no NWL23 position, hidden-rack/bag marginal parity, legal move, tile conservation, exact-world enumerator, rollout covariance, or regret was tested.

The event-key implementation uses keyed BLAKE2b plus rejection sampling; the uniform-marginal claim is conditional on the standard pseudorandom-word model. The next Tier1 slice must construct and freeze deterministic legal fixtures, independently enumerate physical hidden-rack/bag worlds, and verify marginal preservation and state invariants. If the preregistered six-fixture feasibility gate cannot be met without seed-driven discovery, stop and dispose M741 as fixture-infeasible; do not relax the gate or use random-seed substitutions.

No M741 values were viewed, no seeds/data were used, and the source is not frozen. The preregistration's outcome criteria and resource bounds remain unchanged.
