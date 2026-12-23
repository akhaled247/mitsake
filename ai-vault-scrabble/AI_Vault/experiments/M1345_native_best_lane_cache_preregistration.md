# M1345 preregistration — cache best-play lane summaries on the live reply path

## New evidence and mechanism

M1343 found substantial exact sibling lane-input overlap. M1344 then showed the max-score generator was not called in ordinary native 6×4 decisions: its cache had zero hits and zero misses on all 12 roots. Source-path tracing identifies `generate_plays_best_with_context` as the actual depth-two reply generator. M1345 tests lane caching for this distinct live mode, while keeping the M1344 cache flag and context cache opt-in.

Each lane cache entry stores its exact best scored play, unique legal count, and single-tile action identities. The full exact signature includes mode, lexicon, rack, lane tiles/blank flags, anchors, cross masks, perpendicular contiguous tile bytes, orientation, and lane coordinate. Global aggregation preserves scan order, `beats_incumbent` tie semantics, and the existing duplicate-single count behavior. Cache capacity remains 4,096 entries per worker; no partial/deadline-interrupted output may be inserted.

## Screen and gate

Use the same 12 M1273 public views, six supported roots, and 4 trials per root as M1344, with context caching enabled in both arms. Balance order AB/BA. First require exact action parity, 24/24 completed trials, nonzero cache hits on at least 8/12 roots, and best-play score/count parity on all cached fixture calls. Then require at least 10% paired-median whole-decision wall improvement and no root over 5% slower. Report actual per-root cache hits/misses/peak, native and full-decision wall, and action identity. If activation or speed gate fails, close and remove the lane cache from the playing code. This remains a performance preflight; no game-strength inference or default change.
