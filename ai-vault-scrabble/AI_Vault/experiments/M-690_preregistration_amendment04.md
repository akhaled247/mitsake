# M690 preregistration amendment 04

**Date:** 2026-11-16, before any M690 pilot or cohort outcome data.

Stratify all 12-root pilot, development, and held-out cohorts as four opening, four midgame, and four low-bag positions. For each ascending source seed, assign one target phase round-robin by the seed's zero-based offset within that frame (`opening`, `midgame`, `low_bag`). Play the fixed local RandomAgent game until the first position in that assigned phase with at least four legal plays; collect at most one root from that source game. Phase bands are frozen as opening bag count >=71, midgame 20-70, and low bag 1-19. Terminal games, missing phase positions, and positions with fewer than four legal plays are ineligible; continue to the next seed. A split succeeds only if it fills exactly four roots in each phase within its already-reserved 200-seed frame; otherwise stop at the frame boundary and fail feasibility without replacements.

This amendment replaces the unstratified first-eligible-root interpretation in amendments 03 and the base preregistration. It does not change cohort sizes, budgets, treatment methods, metrics, time caps, reference sizes, or seed ranges. Phase-stratified sampling is selected to expose phase-dependent rollout cost and allocator behavior. No M690 cohort or pilot source seed has been used.
