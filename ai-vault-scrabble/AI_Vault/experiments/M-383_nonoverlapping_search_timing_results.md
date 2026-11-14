# M-383 results: nested search timing instrumentation

## Outcome

**Correctness and quality gates passed. No timing panel or strength evaluation was run.** The instrumentation reports root move generation, the PyO3 native search call, and full `SearchAgent.choose` wall time on explicit timer boundaries. Panel aggregation derives non-overlapping native-post-root and Python/outer residuals and rejects nested interval violations beyond the registered 2 ms tolerance.

The root-movegen timer is returned through a thread-local native getter so the existing PyO3 search result tuple retains its previous shape. `rollout_elapsed_ms`, `wall_seconds`, `root_gen_seconds`, and legacy panel keys retain their prior values and meanings. In particular, legacy `root_gen_seconds` still records the whole native bridge interval, not root move generation.

## Verification

- Release wheel built successfully for CPython 3.13; implementation and test/runtime inputs are recorded in `M-383_implementation_freeze.json`.
- Rust library suite: 75 passed.
- Focused bridge, capped-path, aggregation, merge, and compatibility tests: 81 passed.
- Full Python quality floor: 582 passed, 1 skipped.
- `cargo fmt --check`: passed.
- Nested native timing inequalities and 12 stable legal roots passed on regular and capped depth-2 decisions. Synthetic aggregation verified both residuals and rejected overlap beyond 2 ms.

The first full-suite attempt exposed two implementation issues: the initial telemetry transport changed the native tuple shape, and timing arrays were appended at different lifecycle points. M-383 now uses a separate native getter and appends all decision arrays together after a successful `choose`; the final full suite passed.

## Interpretation and next step

M-383 establishes timer-boundary and transport correctness only. It provides no new compute ratio or playing-strength evidence. Any new timing study must have a separate preregistration and use states not used in M-381/M-382. Keep the champion, defaults, EX-182 court, and promotion state unchanged.
