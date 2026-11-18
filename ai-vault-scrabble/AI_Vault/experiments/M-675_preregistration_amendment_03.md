# M675 preregistration amendment 03: pre-analysis blank-token repair

**Date:** 2026-11-16, before any policy-value comparison or heldout analysis.

After the frozen public cohort was collected, the public-only eligibility audit found that the reconstruction helper treated lower-case board tokens (blank tiles assigned to letters) as ordinary tile faces. The collector and raw public cohort are unaffected; no hidden-world values, action values, development outcomes, or heldout outcomes were computed or viewed. Repair `_tile` to use the engine's serialization convention (`?` for an unassigned blank, lower-case letter for an assigned blank) and add a focused round-trip test. Regenerate the public legality/support audit from the immutable cohort, then freeze the corrected analysis source separately from the already verified collection source freeze.

This is a correctness repair before outcome inspection. It does not change eligibility, cohort rows, seed assignments, split, search, action policy, horizon, statistical treatment, compute limits, or pass/falsification criteria. If the regenerated public audit fails legality or tile invariants, stop without evaluating any policy values.
