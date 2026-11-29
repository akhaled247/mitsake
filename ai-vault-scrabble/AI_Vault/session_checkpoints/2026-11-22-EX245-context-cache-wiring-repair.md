# Checkpoint: EX-245 movegen-context cache wiring repair

## Status

Asset-free source and correctness work completed. No competitive evaluation, timing claim, promotion, or production-default change.

## Finding

EX-245 preregistered `search_depth2_movegen_context_cache=true` for depth-2 max-score replies. In the current Rust implementation, `legacy_trial_value` called `generate_plays_max_score`, but only `generate_plays_best` consulted `MovegenContextCacheGuard`. Thus the frozen max-score court did not execute the intended cache intervention. The EX-245 reports' missing cache counters are consistent with this wiring gap. Preserve EX-245's results as historical records, but treat its match outcomes as non-diagnostic for a correctly wired cache. Its seeds and reserved blocks remain unavailable.

## Change

`mitsake/scrabble_native/src/movegen.rs` now consults the existing thread-local board-context cache from `generate_plays_max_score` when the opt-in guard is active. The cached path uses precomputed anchor and lane indexes; the cache-off code path remains as before. Added `cached_max_score_context_matches_uncached_and_reuses_board` to verify exact max score/count parity across two racks on the same board, plus one context build and two reuses.

## Verification

- `rustfmt --check mitsake/scrabble_native/src/movegen.rs`: passed.
- `cargo test --manifest-path mitsake/scrabble_native/Cargo.toml cached_max_score_context_matches_uncached_and_reuses_board --lib`: 1 passed.
- `cargo test --manifest-path mitsake/scrabble_native/Cargo.toml cached_max_score_parity_spans_board_crossings_blanks_and_racks --lib`: 1 passed; covers empty, occupied and crossing boards, varied racks including a blank and no-legal-play rack, with packed cross masks.
- `cargo test --manifest-path mitsake/scrabble_native/Cargo.toml movegen_context_tests --lib`: 8 passed.
- `cargo test --manifest-path mitsake/scrabble_native/Cargo.toml legacy_max_score_reply_path_reuses_the_opt_in_context --lib`: 1 passed, exercising cache reuse through `legacy_trial_value`, the max-score reply function used by the depth-2 trial path.
- `cargo fmt --manifest-path mitsake/scrabble_native/Cargo.toml -- --check` reports extensive pre-existing formatting differences across unrelated Rust files; the changed file passes standalone rustfmt.
- No performance benchmark was run. No official seeds, retired cohorts, or cloud lexicon assets were used.

## Next action

Keep the cache opt-in. The full competitive panel remains blocked by M796 host suspend reliability and M815 NWL23 processing-rights scope. Once both are resolved, re-rank under the active integration mission; if this cache remains a candidate, preregister a fresh performance/strength evaluation with explicit context build/reuse assertions and new authorized data. Do not reuse any EX-245 data or seed reservations.
