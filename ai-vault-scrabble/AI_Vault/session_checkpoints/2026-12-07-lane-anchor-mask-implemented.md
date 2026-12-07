---
title: Lane-anchor-mask candidate implemented (focused Rust only)
audience: agent
agent_load: default
date: 2026-12-07
---

# Status

Implemented the reviewed `covers()` lane-mask candidate in `mitsake/scrabble_native/src/movegen.rs` only. Not preregistered, not bundled as a candidate zip this session, not measured. Seed `20299015` remains unreserved. No maturin, pytest, or benchmark.

## Code

In `scan_line_inner`, fold sorted `anchor_indexes` into a `u16` once per lane call. Empty-board `covers()` still uses the explicit `(CENTER, CENTER)` `any()` test. Nonempty boards test each placed tile's lane-index bit. No start pruning, traversal, dedup, scoring, or API changes. Feature-gated origin/false-reach diagnostics still take the global `HashSet`.

## Tests (exact)

Cwd `mitsake/scrabble_native`. `PYO3_PYTHON` = `mitsake/.venv/Scripts/python.exe`. `PYTHONHOME` = CPython 3.13 `sys.base_prefix`.

```
cargo test --lib lane_anchor_mask -- --nocapture
test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 144 filtered out; finished in 0.02s

cargo test --features maxscore-profile --lib maxscore_profile -- --nocapture
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 146 filtered out; finished in 0.01s
```

NWL23 after-one-greedy **29/406** and empty `AEINRST` **66/2392** were not executed: no in-crate serialized lexicon/board fixtures. Miniature-trie generator tests cover empty-board center, edge indexes 0/14, multiple anchors, blanks, and cached/uncached max-score count parity.

## Diff scope

This session edited only `mitsake/scrabble_native/src/movegen.rs`. Unrelated dirty files were not touched. vs HEAD the file was already dirty (profile diagnostics and other prior work); `git diff --stat` vs HEAD is `1966 ++++++++++++++++++++++++++++++--` (1879 insertions, 87 deletions) and is **not** this cycle's isolated delta.

## Next

Owner: full cargo test, maturin, pytest, ABI-matched candidate zip vs existing baseline snapshot, preregistration, then reserve `20299015`. Do not reuse consumed/retired/invoked-retired seed blocks.
