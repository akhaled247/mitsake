# M-383 — non-overlapping search-stage timing instrumentation

## Question and motivation

M-381 and M-382 exposed that the existing field names do not reflect their timer boundaries. `rollout_elapsed_ms` is the full `_choose_impl` wall time. The Python bridge adds its entire elapsed PyO3 call to `root_gen_seconds`; it includes native root generation, ranking, rollout search, and the bridge call itself. Consequently, M-381's search-plus-rootgen sum double-counted overlapping work, and M-382's `root_gen_ms` and `rollout_ms` fields were both mislabeled. M-382's `stats.wall_seconds` full `_choose_impl` time remains valid for its uniform-rack timing states.

**H1:** Explicit nested timers at the legal root-movegen, PyO3 call, and outer `SearchAgent.choose` boundaries will yield a reliable non-overlapping decomposition. For a serial Rust depth-2 decision, root movegen time must not exceed PyO3 call time, which must not exceed full `choose` wall time, within a small clock-boundary tolerance. Derived residuals will account for the remaining work without double-counting.

This is an instrumentation experiment only. No playing-strength endpoint, no move-value inspection, and no production search-policy change.

## Frozen definitions

For a successful Rust depth-2 choice, record these independently bounded durations in milliseconds:

1. `root_movegen_ms`: Rust monotonic timer immediately around the initial `generate_plays_all`/`generate_plays_all_parallel` call in `search_choose_depth2`. It excludes tile parsing, ranking, candidate evaluation, and reply generation.
2. `native_search_call_ms`: Python monotonic timer around only the `scrabble_native.search_choose_depth2(...)` invocation. It includes PyO3 argument conversion, all Rust work, and result conversion; root movegen is nested within it.
3. `full_decision_wall_ms`: Python monotonic timer from entry to `SearchAgent.choose` through successful return from `_choose_impl`, including any belief update, validation, packing, PyO3, and post-search policy bookkeeping.
4. Derived, non-overlapping residuals: `native_post_root_ms = native_search_call_ms - root_movegen_ms`; `python_and_outer_ms = full_decision_wall_ms - native_search_call_ms`.

Keep legacy `rollout_elapsed_ms`, `wall_seconds`, `root_gen_seconds`, and panel keys unchanged for compatibility. Explicitly document that legacy `root_gen_seconds` is bridge elapsed, not root movegen. New timing aggregations must use only the three fields above and residuals. No legacy field is reinterpreted in this experiment.

## Correctness and regression gates

- Synthetic arithmetic tests verify the residual decomposition and reject negative or overlapping intervals beyond 2 ms timer-boundary tolerance.
- A native integration test runs one deterministic playable position through Rust depth 2 and requires positive root-movegen/native/full durations, 12 legal stable roots, and `root_movegen_ms <= native_search_call_ms + 2` and `native_search_call_ms <= full_decision_wall_ms + 2`.
- Test a capped decision and ensure all completed timer fields remain finite/nonnegative and the full decision still encloses the native call. Do not require exact 96/144 completion in the capped fixture.
- Per-game and panel aggregation tests verify sums/means use the new fields and preserve existing legacy fields unchanged.
- Verify `_SEARCH_DIAG_KEYS` carries the new fields through `merge_external_scores` unchanged.
- Run release wheel build, Rust library tests, focused Python tests, `cargo fmt --check`, and the full Python quality floor. Inspect all code consumers of legacy timing fields and preserve their values/behavior.

## Falsification and scope limits

H1 fails if the nested timer inequalities fail beyond 2 ms on deterministic integration tests, or if the aggregation does not preserve the raw fields. Any such failure blocks later compute matching. Passing these tests establishes clock-boundary correctness, not competitive compute parity or playing strength. A later same-state or game-panel timing study requires a separate preregistration; no M-381/M-382 timing ratio is confirmatory evidence.

## Execution and promotion

No new seeds are reserved. Do not recollect or reinterpret M-381/M-382 data with the new fields. Freeze implementation source, tests, built wheel/extension, lexicon, and protocol hashes before any new timing collection. No champion, default, EX-182, or promotion change.
