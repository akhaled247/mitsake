# M705 pre-collection correction amendment 03

**Date:** 2026-11-17. **Timing:** after Tier1 retry1, before seed reservation or collection.

Final source audit found that the scorer treated `rack_token` (a formatted whole-rack string) as though it returned one tile token per tile when constructing the hidden-rack composition target. That would make the Brier target invalid. Correct the scorer to count each tile's letter and represent blanks as `?`, add a pure Tier1 test for that 27-type count conversion, and retain the existing formatted-rack helper only for replay-label equality checks. The replay selector also receives an explicit per-row seed and actor/profile identity assertion.

Preserve prior Tier1 artifacts and retry1. Rerun the full seed-free correctness/compile/CLI gate as retry2, including the scorer target conversion. This correction changes no hypothesis, source data, scoring definition, state selection, compute budget or thresholds. No seed has been invoked.
