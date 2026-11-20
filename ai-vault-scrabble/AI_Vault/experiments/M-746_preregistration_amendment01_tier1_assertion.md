# M746 preregistration amendment 01: correct medoid-order assertion

**Date:** 2026-11-20. During the frozen seed-free Tier-1 unit fixtures, the `k=world_count` exact-mean test expected the medoid tuple in ascending world order. The registered algorithm specifies deterministic farthest-first selection, so that ordering assertion was stricter than the protocol and incorrect. The observed tuple `(0, 2, 3, 1)` contains each of the four worlds exactly once; no generated cohort case, action value, regret, or outcome was accessed.

Repair only the unit assertion to compare the medoid set against all world indices while retaining the exact weighted-mean assertion. This changes no algorithm, hypothesis, generated data, metric, sample size, budget, or acceptance threshold. Preserve the original freeze and test output; create a new implementation freeze before rerunning the focused fixture or opening the 240-case cohort. The 240 preregistered cases remain unused.
