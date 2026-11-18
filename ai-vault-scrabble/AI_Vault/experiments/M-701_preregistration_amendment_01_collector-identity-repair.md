# M701 amendment 01: collector identity encoding repair

**Date:** 2026-11-17. **Reason:** the first preregistered collection invocation used seed 7010201 and completed its root decision, then crashed while formatting Python candidate identities: the formatter treated an already-normalized integer letter index as a string. It wrote no root row or cost data. The observed failure is a collector implementation defect; no cost outcomes were inspected or saved.

## Disposition and repair

- Retire the entire original local frame 7010201-7010220 from further use. Seed 7010201 was invoked once; 7010202-7010220 were not invoked. Do not retry or reconstruct the first root.
- Repair the identity formatter to encode Python placements as `(row, col, letter_index, blank)` exactly as native telemetry does. Add a focused encoder test and assert the retry seed list.
- Preserve all original M701 thresholds, root construction, action pool, trial count, cap, statistical method, and interpretation.
- After focused Tier 1, cargo check, and a fresh implementation freeze, reserve a completely fresh local NWL23 RandomAgent frame 7010301-7010320. Use each seed once. One amended collection attempt, no replacement roots. Any collector/integrity error stops collection; do not resume this frame.
- M701 remains a cost-predictability diagnostic only. No Macondo, strength, default, champion, or EX-182 inference.

**Falsification impact:** none. The first invocation produced no analyzable cost data. It establishes only that preregistered collector output encoding was incorrect, so it cannot support or refute action-cost predictability.
