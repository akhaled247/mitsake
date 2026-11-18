# M697 preregistration amendment 02: fixed local source-seed map

**Date:** 2026-11-17. **Timing:** before collector implementation is frozen or any local seed is invoked.

To make the registered split fully reproducible, assign development source seeds **6970201-6970700** and heldout source seeds **6971001-6971500**. Each source seed is attempted at most once and yields at most one selected public state. Stop a split when its quota is reached or its 500-seed frame is exhausted. Retire unused seeds at the end; no replacement or expansion. Heldout public-state/action inputs may be predicted only after the development feasibility gate and the treatment implementation are frozen. Rack/style labels remain sealed until prediction hashes are recorded.

This amendment only resolves the exact seed mapping already specified by the preregistered 500-seed-per-split cap. It changes no state eligibility, quota, model, metric, threshold, compute cap, or analysis rule.
