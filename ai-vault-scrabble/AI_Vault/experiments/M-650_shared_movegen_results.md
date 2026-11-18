# M650 shared legal-move generation results

**Date:** 2026-11-15. **Status:** exact native parity passed; frozen local runtime gate failed after the first state. **No Macondo seeds reserved or used.**

The first unbatched persistent style update on seed 65030001 completed with valid normalized rack/style weights but took **4.164 seconds**, above the preregistered 1,200ms cap. The protocol stopped immediately; local seeds 65030002-65030005 were retired unopened.

Source audit found that each style/rack likelihood separately generated the same full legal-play list. A native multi-style function was added to generate legal moves once per rack and evaluate both leave coefficients over the shared list. Its output matched the two existing independent native calls exactly on the frozen opening/midgame fixtures: legal counts matched and probabilities were within 1e-12. Invalid coefficient input was rejected. The focused parity tests passed.

The revised runtime pilot used new seed 65030101. Its first 64-particle/two-style update completed with valid 64/64 particles, normalized weights, and both style components, but took **11.913 seconds**, again failing the 1,200ms gate. The pilot stopped before update two; seeds 65030102-65030105 were retired unopened. This single different state does not establish that shared generation is slower than the first implementation. It does show that the current persistent proposal/action calculation remains infeasible under the frozen budget. No rack-quality or playing-strength conclusion follows.

The native extension built successfully. `cargo test --lib` compiled, but the full Rust suite was interrupted after an unrelated streaming-softmax test exceeded 60 seconds; this is not a pass for the full suite. Focused Python native parity passed. No production defaults or SearchAgent configuration changed.

## Disposition

Reject this batching change as a sufficient runtime solution. Do not use any M650 local runtime seeds again. Preserve the exact output at `M-650_unbatched_runtime_failure.json` and `M-650_shared_movegen_runtime.json`, plus both freezes and parity tests. Next investigate the conditional hypergeometric refill sampler: source inspection shows the initial 64-particle proposal recomputes the same dynamic-programming table for identical public conditioning data. Test exact memo reuse and distribution parity on a fresh local block before any new runtime pilot. Next fresh Macondo seed remains **20271228**.
