# M906 integrity stop diagnosis

M906 retired on seed 20297546 after six valid paired clusters. The uniform arm for seed 20297546 passed its integrity checks. The paired sequential-halving arm exited with status 1 before producing its panel record, so the runner marked the cluster `INTEGRITY_STOP`, retired seeds 20297547–20297551, and kept outcome analysis disabled. Do not read M906 game outcomes for analysis; the registered rule was to stop on the first integrity failure.

## Failure mechanism

The treatment stderr recorded a Rust panic in `scrabble_native/src/search.rs` at the `expect("validated equal-budget sequential-halving schedule")` call. That allocator assumed the configured root maximum was also the runtime root count. In real decisions, legal candidate generation can return fewer roots than the configured maximum. For some runtime counts, such as eight candidates with eight nominal trials, the old equal-stage arithmetic is not integer-divisible and returned `None`; the `expect` converted this ordinary runtime variation into a process panic. The panel runner then observed a missing output file for the failed treatment arm.

## Repair

`equal_budget_halving_rounds` now verifies the requested active set belongs to the runtime candidate count's ceil-halving stages. It keeps equal per-stage work only if every stage's active count divides the common stage budget. Otherwise it uses the existing balanced positive-integer schedule, which consumes exactly `candidate_count * trials_per_candidate` trials across all stages. Serial and parallel callers share this helper, so the correction covers each paired-halving execution path.

A native regression test checks every runtime root count from 2 through 12 at eight nominal trials and asserts that the full schedule is positive and consumes the exact nominal budget. The M906 frozen source and records remain unchanged; this correction is a new source version and requires a fresh preregistration, source freeze, and fresh seeds before any new matched comparison.

## Verification

- `cargo check --tests`: passed.
- Targeted regression: passed.
- `cargo test --lib`: 127 passed, 4 ignored, 0 failed.
- `maturin develop --release`: rebuilt and installed the native extension successfully.
- CLI help smoke check with the source package on `PYTHONPATH`: passed.
- Repository-wide `cargo fmt --check` is not clean because the installed Rust 1.100 formatter reports extensive pre-existing formatting differences across the native crate; touched lines were formatted without reformatting unrelated code.

No M906 outcome analysis or promotion was performed. The one-opponent screen does not establish full-ladder or world-class strength.
