# M697 preregistration amendment 03: exact public-bag quotas

**Date:** 2026-11-17. **Timing:** before collector implementation freeze or seed use.

Resolve “balanced where feasible” as deterministic quotas: development has 13 bag-1, 13 bag-2, and 14 bag-3 states; heldout has 20 states at each bag count. Process each split's seed frame in ascending order, accepting at most the first eligible state/game for a still-open bag quota. Stop when all quotas are filled or the 500-seed frame is exhausted. A quota shortfall is an infeasible split; do not loosen eligibility or replace seeds.

This amendment fixes split composition only and changes no total state count, model, metric, threshold, or runtime criterion.
