# M610 amendment: repeatability on Phase A/B move-disagreement fixtures

**Date:** 2026-11-14. **Class:** development-only follow-up to M609; no predictive or strength inference.

M609's fixed easy fixtures (20270433 and 20270434) reproduced inference diagnostics and true-leave scores 3/3, while detailed search text varied in labelled calls. To test whether M608's replay mismatch is concentrated in deadline-sensitive decisions, this follow-up selects the first two seeds in ascending order among the frozen 19 M608 fixtures whose Phase A and Phase B chosen moves differed. The deterministic selection is seeds 20270436 and 20270438.

Run the same six calls per state as M609: three unlabeled, then three with the already-open true-leave diagnostic label, fixed helper/configuration/seed, 3s context, one thread, and 8s process cap. Compare normalized inference diagnostics (excluding elapsed nanoseconds), inferred-rack count, chosen move, details, and labelled true-leave score. Do not compute a pooled LiftBits estimate, filter or replace calls, or make predictive/strength claims. All 12 calls and raw output must be retained.

This follow-up tests whether exact inference and labelled-score repeatability persist on the first two known move-disagreement states. It cannot repair M608 or justify rescoring its opened labels.

