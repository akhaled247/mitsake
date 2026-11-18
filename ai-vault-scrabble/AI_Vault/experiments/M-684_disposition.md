# M684 disposition: rack preservation did not improve root yield

**Date:** 2026-11-16  
**Type:** Data-generation feasibility only; no decision or strength hypothesis tested.

The frozen one-shot 80-game cohort completed with legal terminal games and tile invariants. Ordinary RandomAgent self-play produced 8 eligible roots in 40 games (development 1/20, heldout 7/20). The public rack-preserving policy produced 7 in 40 (development 5/20, heldout 2/20). All 40 state-directed games ended by six scoreless turns, versus 28 playouts and 12 six-zero games in the ordinary arm. The intervention therefore changed terminal behavior but did not increase eligibility in this small sample. The root counts by bag size were: random, six at bag 3 and two at bag 2; directed, four at bag 3, two at bag 2, and one at bag 1. No policy values or move-quality statistics were computed.

This rejects the specific claim that avoiding rack-out is the main cause of scarce eligible roots. Eligibility remains a low-frequency event, and the large split variation means the small pilot does not estimate a stable difference between generators. Do not retune the rack-preserving policy or merge M684 roots into a future algorithm cohort.

The next experiment scales the unchanged state-directed generator to 200 fresh games (100 per split). Its primary question is whether a larger fresh cohort supplies at least ten eligible roots per split, not whether the generator is strategically better. The M684 and M683 source roots remain excluded.

Artifacts: `M-684_state_directed_cohort_feasibility_preregistration.md`, `M-684_implementation_freeze.json`, and `M-684_generation_cohort.json`. Cohort file SHA-256 `7f6992d623c71356676a7215756f688f3d22e1e8fd95901587fdef35faf52ca3`; embedded cohort digest `b478473c2e603c4b23058a2f0be889564d56be0b990bed7384b9e7e43941773d`. Retire all seeds 6840201-6840280. No Macondo data or seeds used.
