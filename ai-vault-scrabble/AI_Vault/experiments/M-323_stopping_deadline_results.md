---
title: M-323 Macondo adaptive-stop deadline diagnostic results
agent_load: optional
---

# M-323: Macondo adaptive-stop deadline diagnostic

**Result:** Longer helper time made seed 14 stable across all ten repetitions but seed 10 still varied once (`8G QI` once, `8H QI` nine times). The deadline hypothesis is partially supported; it does not explain all residual variability. All 20 calls completed within the five-minute cap without errors.

| Seed | Moves across 10 repeats | Elapsed range |
| ---: | --- | ---: |
| 10 | `8H QI` x9, `8G QI` x1 | 3.05-3.13 s |
| 14 | `8G QI` x10 | 3.09-3.17 s |

The calls used one Simmer thread and a 45-second helper timeout; actual decision time was about 3.1 seconds. See [raw results](M-323_stopping_deadline_diagnostic.json). Increasing available time reduced seed 10's earlier variation from 2 actions in 5 calls to one out of ten, and seed 14 from one out of five to zero out of ten. The sample is too small to estimate a general reproducibility rate.

**Conclusion:** Thread scheduling and time allowance both influence this fixture's choice, but neither produces complete seed-to-action determinism. Stop the helper reproducibility branch here; it is not required for interpreting the original panels and further work would change Macondo's compute/policy regime. Keep all replay results diagnostic-only and use the existing paired seed analysis for strength. No opponent or benchmark configuration changed.
