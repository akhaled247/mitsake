# M654 preregistration: measure the depth-2 cap-meter interval

**Date:** 2026-11-15. **Class:** Runtime, correctness, and measurement infrastructure; audit-only, no change to the substantive-family streak. No Macondo opponent, external seed, strength endpoint, EX-182 setting, default, or champion change.

## Question and mechanism

M653 charged full `decision_elapsed_ms`, but the production cap is checked against a Rust `Instant` that may start after root generation and candidate preparation. Expose the elapsed wall time from the exact `Instant` passed to `cap_reached`, alongside the effective requested cap, existing native-call wall time, and root-movegen time. The diagnostic should resolve whether M653's debt/zero-cap replay charged the correct interval and quantify cap-check overshoot without changing search control flow.

Source audit: `search_choose_depth2` records `call_started`, performs root move generation and candidate preparation, then sets `started = call_started` only when `include_root_gen_in_cap` is true; otherwise `started = Instant::now()` immediately before rollout allocation. Repeated Rust `cap_reached(started, cap_ms)` calls use that `started`. The returned `effective_cap_ms` is the target cap, not observed elapsed. Python `native_search_call_ms` includes the broader native function. This means the missing measurement can be added at the final stats construction, with zero for early exits that never create the cap-meter start.

## Procedure

Add one opt-in-neutral telemetry field, `cap_meter_elapsed_ms`, computed as `started.elapsed()` at the normal completed return and zero on early returns before the cap interval begins. Thread it through the existing native stats tuple into `SearchStats`. Add focused tests using the existing deterministic opening fixture:

1. A zero-cap call reports `depth2_cap_hit`, zero full depth-2 trials, nonnegative cap-meter elapsed, and `native_search_call_ms >= cap_meter_elapsed_ms` within a small timing tolerance.
2. A huge-cap call completes all trials without cap hit, reports nonnegative elapsed, and the same containment relation.
3. Telemetry leaves the selected move and all existing counters unchanged under a fixed seed on both calls, comparing the pre-change baseline captured before edits.

Run Rust formatting/build plus only the focused depth-2 telemetry and cap tests. Record measured samples descriptively; do not set a future bank threshold from them. No live bank replay, performance claim, or Macondo collection in this experiment.

## Validity and falsification

The mechanism passes if the new field is sourced from the exact cap-check clock, serializes without changing the native decision schema's existing values, passes both cap regimes, and preserves the frozen move/counters. Any discrepancy, move/counter change, or timer interval not matching the production `started` instant falsifies the instrumentation implementation and must be fixed before interpreting it. Telemetry values are wall time, not CPU time. The experiment does not establish that a game-level bank improves strength or is feasible under another outer deadline.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\maturin.exe develop --release
.\.venv\Scripts\python.exe -m pytest tests\test_rust_depth2_telemetry.py tests\test_ex047_depth2_cap_rust.py -q
```

Freeze relevant source and fixture inputs before executing the focused tests. Preserve preexisting workspace changes and do not modify official court artifacts.
