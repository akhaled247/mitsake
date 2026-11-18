# M654 results: depth-2 cap-meter timing diagnostic

**Date:** 2026-11-15. **Primary family:** Runtime, correctness, and measurement infrastructure (audit-only; no change to substantive-family streak). **Disposition:** instrumentation and focused gates passed. No strength claim, seed use, court change, or default/champion change.

## Finding

The Rust cap clock is not the full decision wall. `search_choose_depth2` records a native call start, generates root moves and prepares candidates, and then selects the `Instant` used by repeated `cap_reached` checks. When root generation is excluded (the ordinary flat-cap path), the cap clock starts just before depth-2 trial allocation; if `include_root_gen_in_cap` is enabled, it uses the earlier native-call start. The returned `effective_cap_ms` was only the requested threshold. M654 now also exposes `depth2_cap_meter_elapsed_ms`, measured from the exact `Instant` passed to the cap checks through normal search return, through `SearchStats.to_dict()`.

This resolves the interval ambiguity behind the M653 trace charge. M653's full-decision wall is too broad to model the cap ledger. M649 did not preserve cap-meter elapsed per turn, so its rows cannot be retroactively converted; the game-level credit-bank hypothesis remains untested.

## Verification

- Release native build passed with the existing seven dead-code warnings.
- Eight focused tests passed in `test_rust_depth2_telemetry.py` and `test_ex047_depth2_cap_rust.py` after the final frozen rerun.
- Under fixed seed and the empty-board `ATESRIN` fixture, both zero-cap and high-cap moves and trial/fallback counters matched the captured pre-change baseline.
- Ten repeated observations per cap produced:

| Cap | Cap-meter median | Cap-meter maximum | Native-call median | Cap flags |
|---:|---:|---:|---:|---|
| 0 ms | 0.479 ms | 0.772 ms | 1.512 ms | 10/10 hit |
| 1,000,000,000 ms | 1.073 ms | 1.356 ms | 2.075 ms | 0/10 hit |

All 20 repeated moves matched the pre-change move for their cap regime. This tiny synthetic fixture checks instrumentation plumbing and interval separation only; it does not characterize competitive turns or cap overruns at 1.2 seconds.

## Deviations and limits

The initial build command referenced a nonexistent venv executable; a preregistration amendment switched to `python -m maturin`. The first compile caught a PyO3 tuple-arity issue; telemetry was moved into the existing candidate-statistics tuple without changing search behavior. The first post-change focused run revealed `SearchStats.to_dict()` did not export explicit dataclass fields; an amendment added the export. A further test invocation occurred before the corrected treatment freeze because a shell path error prevented the freeze-writing command from running. This sequencing deviation is recorded; the corrected source/fixture freeze was created before the final focused test rerun. The first timing-sample launch failed before data access due import order; the corrected launcher was frozen before the 20-row sample. Failed launches produced no measurements.

No conclusion is drawn from sample timing about 1.2-second budgets, a future banked policy, CPU time, or playing strength. Preserve the M653 ledger as disconnected research code. Next substantive hypothesis selection must use a fresh three-family slate; current Compute-family streak remains 1. EX-182, its thresholds, and all seeds remain unchanged.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests\test_rust_depth2_telemetry.py tests\test_ex047_depth2_cap_rust.py -q
.\.venv\Scripts\python.exe scripts\m654_cap_meter_sample.py
```

See the preregistration and amendments, pre-change baseline, implementation/treatment/sample freezes, and `M-654_cap_meter_timing_samples.json` for the exact record. Do not use the sample to tune future caps.
