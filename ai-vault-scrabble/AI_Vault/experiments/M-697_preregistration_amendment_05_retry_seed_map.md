# M697 preregistration amendment 05: fresh retry seed map

**Date:** 2026-11-17. **Timing:** after attempt 0 was stopped for quota-overfill implementation failure and before any retry seed use. This amendment repairs execution of the existing hypothesis under the registered one-attempt seed policy; it does not inspect or reuse attempt-0 hidden labels or outcomes.

Attempt-0 local source seed frames **6970201-6970700** (development) and **6971001-6971500** (heldout) are fully retired as recorded in `M-697_attempt0_collection_failure.md`. Assign fresh, disjoint retry-1 frames: development **6972001-6972500** and heldout **6973001-6973500**. Attempt each seed at most once and select at most one source state per seed. Preserve the exact amendment-03 quotas (development 13/13/14 for bag counts 1/2/3; heldout 20/20/20) and all original eligibility, likelihood, analysis, coverage, runtime, and gate criteria as corrected by amendments 01 and 04. Any retry-1 failure retires both entire retry frames; no replacement or expansion under M697.

The implementation freeze is retry-specific and must bind this amendment, the corrected quota-capacity check, all collector/predictor/scorer inputs, the environment, native binary, and lexicon before either retry frame is invoked. Attempt-0 rows and labels are never inputs to retry 1.
