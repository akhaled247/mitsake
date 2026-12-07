# 2026-12-05 default-off shadow interval geometry cache

## Scope

Implemented one default-off serial depth-2 score-best experiment: cache only board-only M-346 shadow interval geometry across repeated racks on an identical post-root board; recompute rack-dependent assignments and bounds every call.

Production control remains exhaustive `generate_plays_best`. The diagnostic `generate_plays_best_shadow_audit` path is still unused by default search. Treatment is `search_depth2_shadow_interval_cache` / `shadow_interval_geometry_cache` (false by default).

## Feature limits

- Serial depth-2, inner eval `score`, `reply_topk == 0`, `reply_score_uniform` false, not parallel.
- Static-equity, equity, top-k, softmax, and parallel callers still use their existing generators, never score-only shadow bounds.
- Per-search thread-local cache keyed by exact board bytes, exact cross-mask vector, and `trie_generation()` (trie is held for the decision; cache cleared at decision start/end).
- Tie identity: prune only when lane bound is strictly below the incumbent score.
- Deadline or uncertain exact assignment falls back to exhaustive `generate_plays_best`.

## Tests

Focused Rust: `cargo test --lib shadow_interval_geometry_cache` → 7 passed.

No M-334/M-335/M-346 position data, no NWL23 assets, no strength panel.

## Defaults

Champion and production defaults unchanged.
