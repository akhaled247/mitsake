# M650 amendment: shared legal-move generation across styles

**Date:** 2026-11-15. Registered before the batching implementation. M650's original local runtime pilot stopped after seed **65030001**, update 1 took 4.164 seconds (above the frozen 1.2-second gate), and the remaining seeds 65030002-65030005 are retired unopened. The result is a cost failure for the first implementation; it does not test predictive quality.

## New mechanism

The first implementation invokes the native normalized action-likelihood routine once per style and rack, regenerating the same full legal-move list for every style. Add one opt-in native operation that generates the legal replies once for a rack, then evaluates all registered leave coefficients over that shared list. It must return exactly the same per-style action probabilities and legal-move counts as the existing independent calls. The Python fallback may remain serial; the registered timing court uses the frozen Rust engine.

## Correctness and runtime experiment

1. Before external seeds, test exact probability/count parity between the batched operation and the existing per-coefficient Rust operation on fixed reachable boards/racks and all-legal observed plays. Require exact counts and absolute probability difference <=1e-12 for coefficients 1.0 and 1.25; also test invalid coefficient rejection.
2. On five fresh local NWL23 reachable-state seeds **65030101-65030105**, run the same 64-particle/two-style/two-observation filter used in the first pilot. Keep T6, equal style prior, two styles, and the per-update cap fixed at **1,200ms**; total cap 600 seconds. Require all ten updates valid, normalized and invariant-preserving, each <=1,200ms. Do not inspect action quality or use M650/M641/M642/M649 labeled outcomes.
3. Freeze source/runtime/lexicon/native extension before either step. No Macondo seed is reserved by this amendment. On any parity/runtime failure, stop before any external rack labels. No threshold relaxation or retry; these five local seeds are retired after use.

Passing only establishes that shared move generation preserves exact likelihoods and makes this bounded implementation feasible on the pilot states. It is not a rack-prediction or strength result.
