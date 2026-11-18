# M711 preregistration amendment: enforce one root per source game

**Date:** 2026-11-17. No hypothesis, decision rule, split, selection, metric, threshold, or resource cap changes.

The first M711 collector launch revealed that its two seat wrappers each maintained an independent `captured` flag. At 10/40 seeds it had appended 15 rows, and at 20/40 it had appended 29 rows, allowing up to two roots per game and violating the preregistered one-root/game cohort. The process was interrupted before collection completed or any cohort artifact, selection, policy value, or outcome was written. This frame is invalid and excluded in full.

Retire the entire local seed frame **7110201-7110240**. Correct the collector to share one captured-seed set across both seat wrappers. Add and pass a no-data test that plays one deterministic smoke game and asserts at most one eligible row for that seed. Preserve source freeze v1; create a versioned source freeze v2 after the correction, with fresh source seeds **7110301-7110340**. Then collect the preregistered one-root/game cohort once. No M711 root values have been opened and no M709/M710 states are reused.
