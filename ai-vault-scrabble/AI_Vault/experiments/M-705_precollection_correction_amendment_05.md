# M705 pre-collection correction amendment 05

**Date:** 2026-11-17. **Timing:** after Tier1 retry3 and the first M705 freeze, before seed reservation or collection.

The source/runtime freeze `M-705_implementation_freeze.json` (file SHA-256 `e0affa830b2970b766dcb518d25095872ca1c9a60ff2746d45ad8b41becad32e`) predates the final seat-schedule validator/helper and retry3 source set. It is stale and must not authorize collection. No M705 seed is reserved or invoked; no collection manifest exists.

Preserve that freeze as `M-705_implementation_freeze_initial_stale.json`. Produce a superseding freeze after a final seed-free Tier1 retry, pinning the archived freeze, the final selector and scorer, and all amendments. The experiment, maps, seeds, selectors, metrics, compute limits, and thresholds remain unchanged. The new freeze is the only collection authority.
