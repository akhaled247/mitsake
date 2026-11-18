# M692 preregistration amendment 01: inference deadlines

**Date:** 2026-11-16. **Timing:** Before implementation, seed reservation, collection, or labels.

Carry forward the established per-state inference limits from corrected M680: 1,200ms maximum for the exact treatment and 500ms maximum for the 64-particle control. A treatment over 1,200ms is recorded as an update failure and uniform fallback; it is not scored as an exact prediction. A particle control timeout/fallback is likewise recorded and included as a coverage failure, not silently omitted. Predictive advancement additionally requires at least 75% of selected states to have both predictions completed within their limits, no exact call above 2,000ms, and zero integrity failures. If fewer than 20 valid game groups or the runtime/coverage gates fail, labels remain unopened and the result is infeasible. All other estimands and statistical gates remain unchanged. This amendment is prospective; no M692 data exist.
