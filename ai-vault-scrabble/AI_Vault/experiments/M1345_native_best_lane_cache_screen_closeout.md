# M1345 closeout — native best-play sibling lane cache

**Result: preregistered activation and speed gates failed; prototype rejected and removed from the playing tree.** On 12 public depth-two roots with identical 6×4 work in both arms, all 12 selected actions matched and all 24 trials per arm completed. The live best-play lane cache hit on only 3/12 roots: 36 hits, 14,751 misses, and 1,440 peak entries. The activation gate required hits on at least 8/12 roots. Paired candidate/control whole-decision wall ratio median was 1.054 (5.37% slower), with seven roots over 5% slower; separate arm medians were 104.4/96.2 ms. The registered 10% gain gate failed.

The exact cached best-play/count fixture passed, including two sibling boards, a blank, and cross checks. M1344 showed zero max-score activation, and this best-play extension reached too few reusable lanes to repay its cost. Both lane-cache modes are removed. No production default or strength claim follows.

Inputs are the same 12 M1273/M1126 public views. Source and trace hashes plus all per-root times/cache counts are in `M1345_native_best_lane_cache_screen.json`. The rejected candidate diff is retained in `M1345_native_sibling_lane_cache_candidate.patch` so the exploratory result can be replayed. The M1344 max-score precursor result is in its separately frozen artifact.
