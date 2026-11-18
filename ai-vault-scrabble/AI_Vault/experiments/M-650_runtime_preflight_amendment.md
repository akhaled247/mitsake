# M650 amendment: local integrated-filter runtime pilot

**Date:** 2026-11-15. Frozen before the runtime pilot; no external game data or rack labels are used.

Generate five reachable NWL23 states from local game seeds **65030001-65030005**. For each seed, produce two consecutive own-play/opponent-play transitions using deterministic maximum-score legal plays, then run the opt-in 64-particle, two-style persistent filter once per transition. Use the existing public-view boundary for inference; the actual opponent rack remains hidden from the filter call. Record elapsed time, update/fallback status, ESS, posterior normalization, and rack/tile invariants. Hard cap 600 seconds, no replacements or additional pilot positions.

Pass requires all ten updates to complete with `updated=true`, finite normalized style and rack weights, valid tile/rack transitions, and each update <=1,200ms. Any failure stops before the conditional Macondo cohort. This is a local runtime/feasibility test, not calibration or strength evidence. Seeds are retired after use. The production default and SearchAgent configuration remain unchanged.
