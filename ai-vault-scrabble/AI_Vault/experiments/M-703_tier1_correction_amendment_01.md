# M703 Tier 1 correction amendment 01

**Date:** 2026-11-17; before any M703 data seed use. The initial focused Tier 1 run produced 9 passes and one failure in the hand-written rank-blend fixture: expected top action index 2, but the frozen rank arithmetic correctly selected index 1 (`[-0.75, 0.75, 0.0]`). This was an incorrect test expectation, not a code or mechanism defect. Preserve initial FAIL artifacts `M-703_tier1_results.json` and `M-703_tier1_pytest.log` unchanged.

Repair only the fixture expectation to index 1. Keep the 0.25 coefficient, source frames, experiment hypothesis, and all gates unchanged. Rerun focused Tier 1 under retry1-specific artifacts, then freeze before any source seed use. No data seeds were invoked.
