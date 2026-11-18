# M685 disposition: fixed 100-game split did not meet both floors

**Date:** 2026-11-16  
**Type:** Data-generation feasibility only.

The frozen M684 state-directed generator completed 200/200 fresh NWL23 games with tile invariants intact. It yielded 8 eligible public roots among development seeds 6850001-6850100 and 17 among heldout seeds 6850101-6850200. The preregistered criterion was at least 10 in each split, so the sample-size sufficiency hypothesis failed in development. No action support was ranked, no exact root values were computed, and no MCTS output was generated.

Retire seeds 6850001-6850200. Do not add seeds to M685 or pool M683/M684 roots. This result indicates substantial seed-split variability at the observed eligibility rate; it does not adjudicate the search algorithm.

The next experiment will change the cohort sampling design: pre-register a bounded seed frame and stop at the first ten eligible roots in each split, before examining any algorithm values. This is a fresh data-generation protocol, not a post-hoc extension of M685. It will retire the entire reserved seed frame whether the quota succeeds or fails. If a cohort is obtained, run only a separate exact-oracle feasibility check before considering MCTS evaluation.

Artifacts: `M-685_state_directed_cohort_scale_preregistration.md`, `M-685_implementation_freeze.json`, and `M-685_public_cohort.json`. Cohort file SHA-256 `2239cf0ecceeeba765f83fd23cfc30be90b07dc52c5ef03d6b2abde3bb8ac558`; embedded cohort digest `84d5a33e0b32133abe93d6a0e63c74e0dfc41567bdfa7375476375b6d1afb69a`. No Macondo data or seeds used.
