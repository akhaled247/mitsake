# M539 corrected GCG geometry and true-leave diagnostic results

**Date:** 2026-11-13. **Classification:** opened-trace mechanism diagnostic; not playing-strength or independent-confirmation evidence.

## Result

All five histories passed exact Macondo parity; all 15 preregistered inference calls completed without process timeout, and all 15 calls attempted inference with complete posteriors. The preregistered budget-10 directional gate (positive true-leave LiftBits in at least 3/5 groups) passed exactly: **3/5**.

| Inference budget | LiftBits by position (game 0-4) | Positive groups | Median inference time | Context expired |
|---:|---|---:|---:|---:|
| 1 | +0.000, +0.000, -0.000, +0.000, -0.000 | 0/5 | 0.635s | 5/5 |
| 5 | +0.283, +0.045, +0.027, -0.077, -0.548 | 3/5 | 2.762s | 5/5 |
| 10 | +0.915, +1.331, +1.267, -0.071, -0.517 | 3/5 | 5.518s | 5/5 |

The 1-simulation posterior matched the prior to numerical precision. At 10 simulations, the first three positions improved true-leave probability by +0.915, +1.331, and +1.267 bits; the remaining two changed it by -0.071 and -0.517 bits. Thus more inference was informative but not uniformly helpful. The five-state count is descriptive; no uncertainty or generalization claim follows from it.

## Runtime and validity limits

Every helper process exited normally and reported a complete posterior. However, Macondo reported `context deadline exceeded` in **15/15** decisions at the frozen 3-second decision timeout. Measured inference alone took 0.53-8.47 seconds; median at budget 10 was 5.518 seconds. This means the result demonstrates a working history-aware posterior mechanism in this isolated helper, but also exposes a decision-deadline mismatch. It does not demonstrate that these budgets can be used within the configured clock or improve move choice.

The corrected GCG serializer extended actual main-word geometry over contiguous existing cells and emitted dots for all pre-existing cells. Preflight validation used `MACONDO_BOT_VALIDATE_ONLY=true` and performed no inference. The five fixtures are the already opened M530 states reused by M538; M538 and M539 are not pooled.

## Reproduction and artifacts

- Preregistration: `M-539_corrected_gcg_geometry_true_leave_diagnostic_preregistration.md`
- Frozen inputs and hashes: `M-539_implementation_freeze.json` (25 files; all hashes match)
- Integrity audit: `M-539_integrity_audit.json`
- Raw output: `M-539_corrected_gcg_true_leave_diagnostic.json`
- Fixture generator: `mitsake/scripts/m539_corrected_gcg_fixtures.py`
- Runner: `mitsake/scripts/m539_corrected_gcg_true_leave_diagnostic.py`
- Reproduce: `mitsake\.venv\Scripts\python.exe mitsake\scripts\m539_corrected_gcg_true_leave_diagnostic.py`

No production code/default, champion, benchmark threshold, seed inventory, or promotion status changed. Next: investigate context-bound inference scheduling and validate true-leave signal on a fresh, unopened history cohort before any playing-strength comparison.
