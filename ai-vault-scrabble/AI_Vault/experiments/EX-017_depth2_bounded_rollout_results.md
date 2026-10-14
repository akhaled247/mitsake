# EX-017 results — profile gate only

Decision: **D-019**. Do not adopt `rollout_depth=2`. No confirmatory match. No strength claim.

## Gates

| Gate | Result |
| --- | --- |
| Pytest Python | exit 0, 163 collected, 2 skipped |
| Pytest native | exit 0, 163 collected, 2 skipped |
| §G control counters | pass (24 max-score calls, 0 depth-2 gens) |
| §G treatment accounting | pass (`full + fallback = 24`; empty-bag full = 24) |
| §G native wall ratio ≤ 2.05 | **fail** (3.878) |
| §K estimate ≤ 1200 s | **fail** (~2448 s point, ~1726 s if half the anchor is heuristic) |
| 40-game match | **not run** |

## What was implemented

Opt-in `SearchAgent(rollout_depth=2, rollout_depth_ms_cap=2500)` and match flags `--search-rollout-depth` / `--search-rollout-depth-ms-cap`. Default depth stays 1. Trial order at depth 2 is `(trial, candidate)`. A partial depth-2 utility is discarded and that trial is scored with the legacy formula. Later trials in the same `choose()` stay at depth 1 after a cap hit or a depth-2 exception. `view.unseen` is not mutated. No CRN and no isolated sampling on this experiment.

## Why this is not a strength rejection

The second-ply code path did run (empty-bag: 24 full trials). The authorized match was blocked by cost. HY-016's spread claim remains untested. A later experiment needs a cheaper best-play generator before another match (HY-019). Do not lower the 2.05 ratio or raise the 1200 s ceiling in this preregistration.
