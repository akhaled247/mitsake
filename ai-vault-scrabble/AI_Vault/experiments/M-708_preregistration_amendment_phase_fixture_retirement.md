# M708 preregistration amendment: robust high-bag source fixture

**Date:** 2026-11-17. No model, hypothesis, bounds, thresholds, or computational gate changes.

The Tier2 attempt declared in amendment 02 completed local adaptive/exact evaluations for the first nine seeds, then stopped at seed 7080410 because a game generated from the high-bag setup crossed below the registered high/low boundary after the own and observed opponent turns. The whole frame **7080401-7080420 is retired**; partial runtime rows are not saved, scored, or used. This is fixture-construction failure, not evidence about the adaptive method.

The high-bag fixture now advances self-play only until the bag is at most 60 tiles before the two measured actions, leaving ample margin above the 10-tile phase boundary. Before the next attempt, verify phase assignment and legal transitions on five separate smoke fixtures per phase using seeds 7080991-7081000. The next and final local Tier2 frame is **7080501-7080520**, artifact `M-708_runtime_preflight_retry3.json`; all original profile/phase balance and gates remain unchanged. The smoke seeds are fixture validation only and excluded from Tier2 metrics. No Macondo seed is used.
