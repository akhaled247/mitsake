# M692 Tier 1 correction-only retry amendment 01

**Date:** 2026-11-16. **Scope:** Test/schema error-message ordering only; written before retry and before any source-seed invocation or outcome data.

The initial Tier 1 artifact `M-692_tier1_results.json` is FAIL: 10 tests passed and two failed because the new strict-schema checks rejected injected hidden rack fields with the generic "schema mismatch/unknown field" message before the explicit hidden-state guard. The tests correctly require an explicit hidden-state rejection. Move that guard before strict schema rejection in `deserialize_view` and `assert_public_row`; do not change accepted schemas, predictor behavior, outcome definitions, or any M692 gate. This makes hidden-field rejection explicit and fail-closed. Retry the same frozen 12-test Tier 1 suite once. Preserve the initial failure and retry artifacts separately. No M692 source seeds, predictions, or rack labels were used.
