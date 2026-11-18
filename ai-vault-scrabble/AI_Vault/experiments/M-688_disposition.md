# M688 disposition: bounded public search missed the runtime gate

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (substantive streak=2).  
**Strength hypothesis:** Untested; no Macondo seeds were reserved.

M688's focused Tier 1 passed 13/13 tests, including public-template tile conservation, hidden-world-invariant choice under common scenario seeds, and legal root output. The local phase-stratified runtime preflight completed six legal choices on one deterministic random source game: two opening, two midgame, and two lower-bag states. Median choose-call latency was 1,124.1ms; p95 and maximum were 2,661.5ms, above the preregistered 1,000ms p95 and 1,200ms hard ceiling. Two of six calls crossed 1,200ms. The calls completed only 1-10 simulations each, despite a 96-simulation cap.

This is a runtime feasibility failure. Do not reserve the Macondo panel seeds, raise the time cap, or treat the selected moves as strength evidence. The agent's deadline is cooperative only between complete simulations; a single expensive rollout can exceed the decision budget. The source path also materializes full Python legal-move lists for top-equity root support and second-decision support. The preflight measured total latency only, so the precise per-component attribution remains a hypothesis for a fresh instrumented pilot.

Retire local runtime block 6880001-6880040; only source seed 6880001 was used. Tier 1 fixture seeds 6881001-6881003 are also retired. No external Macondo seeds were used. Keep the M688 prototype opt-in and unpromoted. See `M-688_tier1_results.json`, `M-688_runtime_preflight.json`, and the M688 source files.

## Next direction

M687's evidence explains why the next search attempt should target computation structure, but M688 makes the current substantive Search streak two. Under the research diversity policy, route the next substantive hypothesis to a different family. The post-M688 slate selects root action support: use the existing native top-K static-equity move generator to avoid Python full-list materialization, and progressively widen second-decision support as information-node visits grow. This is a distinct action-support mechanism, not a clock-constant retune. Validate exact top-K parity and deadline behavior on fresh local states before any external seed reservation.
