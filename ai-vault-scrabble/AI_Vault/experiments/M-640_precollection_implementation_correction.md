# M640 pre-collection implementation correction

**Date:** 2026-11-15. **Timing:** after an initial implementation freeze was generated, before collection and before any M640 outcome data existed.

Review of the collector/scorer found that a game stopped at the registered 16-ply cap must carry `turns_observed=16` in its panel record for the frozen scorer to verify the cap. The scorer also needs to retain and validate pass actions as excluded non-play actions instead of rejecting the whole cohort. Add explicit empty-support handling so an infeasible held-out cohort can be archived as a JSON result.

This is an implementation-correctness repair only. It changes no hypothesis, model formula, gamma grid, seed block, game split, sample minimum, metric, statistical gate, helper context, search setting, or collection deadline. No M640 collection has started. Preserve `M-640_development_freeze.json` as a superseded pre-collection freeze; the corrected sources will use a separately named `M-640_development_freeze_v2.json`, whose hashes are checked before collection.
