# M642 Tier 1 correctness and runtime gate

**Date:** 2026-11-15. **Status:** PASS; fresh Macondo collection may proceed only after the implementation freeze is written and validated.

## Correctness evidence

- `maturin develop --release` completed successfully for `scrabble_native` (release profile).
- `python -m pytest tests/test_m642_leave_likelihood.py tests/test_ex279_softmax_posterior.py tests/test_observed_play_posterior.py -q` passed all 27 tests.
- New tests compare the native gamma=1 path with the established equity softmax and the gamma=1.25 scalar, batch, and budgeted paths with an independently enumerated full-legal-play Python softmax on NWL23/KLv2. The reference probability vector sums to one; the native path returns zero for an unsupported action; invalid coefficients and temperatures are rejected; a zero-time budget returns an incomplete empty batch.
- The updater integration test confirms both coefficients reach its normalized batch likelihood path, same-seed treatment predictions replay identically, and a partial deadline batch falls back without exposing a partial posterior. Existing posterior regression tests pass.
- Release native extension SHA-256: `6eb912310773b060d83e04c9824f6cfe9daceb38b082a458fadc7b2700ab43c0`.

## Runtime feasibility

The frozen 64-particle, 64-rack-batch, 500 ms deadline-aware update was measured on a synthetic legal transition using the production NWL23 lexicon. The observation was CATS completed by adding S after the public CAT board; candidate rack proposals and refill transitions were sampled by the production updater. Four calls per arm used independent fixed RNG seeds; elapsed wall time covered the complete posterior updater.

| Arm | Wall time (ms), calls 1–4 | Completed within 500 ms |
| --- | --- | ---: |
| gamma=1.0 | 1302.270, 18.340, 17.610, 17.236 | 3/4 (75%) |
| gamma=1.25 | 16.868, 17.660, 18.381, 18.149 | 4/4 (100%) |

The first control call exceeded the cap; it is counted as a miss. The frozen threshold is at least 75% for each arm, so this synthetic feasibility gate passes exactly at the control boundary. No Macondo pilot or M642 panel data has been read or collected. The preregistered game block remains reserved and unused.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m642_leave_likelihood.py tests/test_ex279_softmax_posterior.py tests/test_observed_play_posterior.py -q
```

The four-call timing sample used `update_rack_posterior` with `particle_budget=64`, `temperature=6.0`, `max_inference_seconds=0.5`, `inference_batch_size=64`, `deadline_aware_batch=True`, `normalized_softmax=True`, and `batch_normalized_softmax=True`; gamma was 1.0 or 1.25. The transition fixture is reconstructed from `tests/test_observed_play_posterior.py::_transition_views`, with both public views switched to `get_cached_lexicon(default_lexicon_path())` (NWL23).

The correctness gate is algorithm-path parity. The timing gate is feasibility evidence on one synthetic position only; actual per-state times, deadline fallbacks, update fractions, and rack-prediction quality remain to be measured on the fresh cohort.
