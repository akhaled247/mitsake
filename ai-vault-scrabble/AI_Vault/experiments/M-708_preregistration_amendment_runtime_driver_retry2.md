# M708 preregistration amendment: game-over API correction and fresh runtime frame

**Date:** 2026-11-17. No hypothesis, method, threshold, or phase/profile allocation changes.

Following amendment 01, the next runtime-driver launch again stopped before completing any transition: it used `Game.is_over`, but the authoritative game field is `Game.over`. `Game.new` initialized the first fixture seed 7080301 before the attribute error. Retire the entire 7080301-7080320 frame. No candidate probabilities or posterior outputs were evaluated.

The driver now uses the correct field. Before the next experiment frame, run a no-data Tier1 driver smoke using separate fixed fixture seeds 7080991 (high bag) and 7080992 (low bag), verifying legal complete transitions and phase assignment. If that passes, the only eligible Tier2 retry is **7080401-7080420**, with all original gates unchanged; output `M-708_runtime_preflight_retry2.json`. This fresh frame replaces the retry1 frame declared in amendment 01. No Macondo seed is consumed.
