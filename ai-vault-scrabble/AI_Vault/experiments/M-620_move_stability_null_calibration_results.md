# M620 results: null calibration of the move-stability stop rule

**Disposition:** No material false-superiority rate found in the two tested independent bounded null laws. Corrected simulation is exploratory because a tie-breaking mismatch was found after the first run. No engine or strength change.

## Result

The source rule was exercised with its actual court schedule: 12 arms, 16 rounds, four observations per arm per round, three matching most recent leaders, and a leader-runner gap greater than 1.96 times the armwise standard-error estimate.

| Equal-mean return law | False superiority declarations | Wilson 95% interval | Preregistered interpretation |
|---|---:|---:|---|
| Rademacher (+1/-1, p=.5) | 800 / 100,000 (0.800%) | [0.747%, 0.857%] | Upper endpoint <=5% |
| Bounded skew (+3 p=.1; -1/3 p=.9) | 217 / 100,000 (0.217%) | [0.190%, 0.248%] | Upper endpoint <=5% |

Both corrected intervals are well below the preregistered 5% threshold. In these two IID bounded null models, the repeated leader-stability condition makes the source rule conservative. This does not establish useful power when one move is slightly better, coverage under dependent/nonstationary returns, or calibration for every real Scrabble position.

## Correctness deviation and disposition

The first simulation run was invalid: NumPy selected the first arm on equal means, but Rust's `Iterator::max_by` selects the last. Since discrete distributions often tie, the first output is retained but excluded from inference. The runner was corrected and the same preregistered seeds were rerun to preserve the frozen design; because this repair followed outcome inspection, the corrected result is exploratory and cannot serve as independent confirmation. The preregistered research gate did not indicate a calibration failure, so no confirmation cohort was launched.

The existing focused Rust tests for the rule passed 2/2; the Python runner passed compilation, schedule fixtures, zero-variance and deterministic-repeatability checks. The result is a synthetic calibration diagnostic, not move-quality or strength evidence. The opt-in policy and production defaults remain unchanged.

## Artifacts

- Preregistration and external audit: `M-620_move_stability_null_calibration_preregistration.md`, `M-620_external_research_audit.md`.
- Initial invalid output/freeze: `M-620_null_calibration_results.json`, `M-620_implementation_freeze.json`.
- Corrected exploratory output/freeze: `M-620_null_calibration_corrected_results.json`, `M-620_corrected_implementation_freeze.json`.
- Runner: `mitsake/scripts/m620_move_stability_null_calibration.py`.
- Reproduce the corrected exploratory run with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m620_move_stability_null_calibration.py`; it writes separate corrected artifacts.

No thresholds, benchmark definitions, champion status, or official promotion criteria changed.
