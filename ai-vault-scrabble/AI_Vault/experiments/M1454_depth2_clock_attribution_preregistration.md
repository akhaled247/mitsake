# M1454 preregistration: depth2 clock overrun attribution

## Question

Which depth2 pipeline stage accounts for the 3,874.171 ms candidate call observed at the M1453 smoke root, despite an 1,800 ms cap? This is an outcome-blind, one-root instrumentation diagnostic; it cannot establish playing strength or authorize a match panel.

## Procedure

Use one fresh seed, 20303717. Starting from the seeded deal, use one shared depth1 6x4 SearchAgent call per common SearchAgent turn and one pinned Macondo SIMMING call per common opponent turn until the first public SearchAgent turn with 7–14 bag tiles. Clone the shared SearchAgent state. Call depth1 on one clone and depth2 6x4 on the other, with the same 1,800 ms rollout cap and 2,000 ms total decision deadline as M1453. Stop at the root; do not apply continuations, calculate terminal outcomes, or analyze move quality.

Freeze script, M1453 helper, engine/native build, lexicon, Macondo binary/data/helper, seed registry, and execution environment before invocation. Report external elapsed time plus `SearchStats` cap, root move-generation, native-call, full/fallback-trial, deadline-overrun, and interruption telemetry. Do not change source or clock limits during this diagnostic.

The only endpoint is stage attribution. Regardless of result, this diagnostic cannot reopen M1453 or authorize M1455 strength matches. The seed is one-shot and remains retired after invocation.
