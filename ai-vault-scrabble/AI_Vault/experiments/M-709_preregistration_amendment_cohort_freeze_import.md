# M709 preregistration amendment: cohort-freeze import path

**Date:** 2026-11-17. No cohort rule, split, candidate, metric, threshold, or seed change.

The public-only M709 cohort was collected successfully on seeds 7090201-7090240 and sealed at SHA-256 `6951b530b8cccaf8e7f5a3c03c6cb34265da641f26c9e7c4e0744b586555e251` (38/40 games contributed a first eligible root). The first cohort-selection-freeze command stopped before opening any policy values because `m709_freeze_cohort.py` lacked the repository package path setup and could not import `scrabble_engine`. No cohort freeze or root analysis artifact was written.

The import path is corrected. Because the freeze-cohort script is part of the implementation manifest and changed after collection freeze v1, preserve v1 unchanged and create a versioned analysis/runtime freeze v2 before selecting roots or evaluating values. Verify v2 before running the cohort selector. The collected public data and original preregistered selection rule remain unchanged; no seed replacement or label access occurred.
