# 2026-12-05 shadow interval geometry cache: hit path by reference

## Scope

Default-off serial depth-2 score-best cache (`search_depth2_shadow_interval_cache` / `shadow_interval_geometry_cache`) no longer deep-clones cached lane geometry on a hit.

## Design

`generate_plays_best_shadow_cached` get-or-inserts thread-local `SHADOW_GEOMETRY_CACHE` and keeps the `RefCell` borrow only for that call. Rack-specific bounds use cached intervals/indexes by reference. Sorted processing owns `(upper_bound, lane_idx)` only; `scan_line` reads lane anchors/indexes from the cache entry.

Call graph: `shadow_lane_anchor_bounds_from_intervals` and `scan_line` do not re-enter this cache. Nested `generate_plays_best_score_search` in `search.rs` runs between completed calls. Uncertain/deadline fallback still runs `generate_plays_best` after this borrow ends.

## Tests

`cargo test --lib shadow_interval_geometry_cache` in `mitsake/scrabble_native`: 7 passed.

## Defaults

Unchanged. No strength or timing claim.

## Final disposition

The code was reverted after the required full pytest gate failed (19 failed, 1490 passed, 1 skipped). The benchmark emitted stub zeros, so the hypothesis remains unmeasured. See root RESEARCH_LOG.md for failure details.
