# M677 preflight freeze-path correction

**Date:** 2026-11-16. Before any local game started, a final read-through found the runner still pointed at the v1 freeze path after the schema correction. The v2 freeze therefore cannot validate the current runner hash. No seed or game was invoked by this read-through; local seeds 6770001–6770020 remain unused.

Point the runner to v3 and supersede the previous snapshots with `M-677_runtime_implementation_freeze_v3.json`. All registered mechanisms, tolerances, source-state selectors, local seeds, and runtime gates remain unchanged. Preserve v1 and v2; validate v3 hashes and rerun focused tests before the one cohort attempt.
