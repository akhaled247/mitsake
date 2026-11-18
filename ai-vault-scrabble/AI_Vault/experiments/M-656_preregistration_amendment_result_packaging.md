# M656 preregistration amendment: result packaging correction

**Date:** 2026-11-15. This amendment permits one corrected execution of the already-frozen synthetic resource pilot. It does not change the hypothesis, model, inputs, seed, compute schedule, thresholds, or evaluation metric.

## Observed failure

The first requested Colab T4 run allocated successfully and cleanup was confirmed. The notebook runner completed the timed training/inference code path but raised `NameError: __file__ is not defined` while computing the runner hash for the final JSON. Consequently `/content/m656_transformer_feasibility.json` was never written. The downloaded notebook log is `M656-transformer-feasibility-log.ipynb` (SHA-256 `83E09BDF03415AFBCDCF58AD6B0B67A64AA56DCE140FAC6D182ABC6F8347AD2E`). An independent notebook-output inspection found only this error output; no timing, memory, loss, or gate metric was emitted or inspected. The reported 146.81-second job duration is only total wall time and is not an arm-level result.

## Correction and allowed rerun

The source now resolves its hash from the uploaded `/content/m656_transformer_feasibility.py` when executed in a notebook without `__file__`. Locally, it continues to hash its own source path. The change is limited to result serialization and does not touch any model/training/timing code. Freeze the amended source hash in `M-656_implementation_freeze_v2.json` before execution.

The original preregistration said no retries. A single corrected run is allowed here as a correctness/protocol repair because the first run emitted no outcome metrics and did not complete the registered artifact output. It must use a fresh Colab session, the same requested T4, the same synthetic seed 65601, identical schedule and gates, and the same hard 900-second timeout. Do not use the failed session (it was confirmed terminated), inspect any new metric before the full output is captured, or permit any further retry. If this run fails integrity or cleanup, close M656 as infeasible/unresolved and preserve all outputs.

This is an infrastructure-only repair for an already-registered feasibility pilot; it does not reset or advance the substantive-family streak. No game or Macondo seed is used.
