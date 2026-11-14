# M540 context-bound inference diagnostic results

**Date:** 2026-11-13. **Classification:** single opened-state source mechanism diagnostic; no strength inference.

## Result

The isolated one-line source change confirmed parent-deadline propagation. Original budgeted inference used `context.WithCancel(context.Background())`; the treatment uses `context.WithCancel(ctx)`, where `ctx` is the `BestPlay` decision context. All three exact history preflights passed and all calls exited without process timeout.

| Decision cap | Process wall | Inference seconds | Leaf mini-sims (budget 10) | Context status | True-leave LiftBits |
|---:|---:|---:|---:|---|---:|
| 3s | 3.24s | 3.03s | 5/10 | context deadline exceeded | -1.279 |
| 6s | 6.26s | 6.07s | 10/10 | context deadline exceeded | +0.915 |
| 12s | 12.10s | 6.41s | 10/10 | context deadline exceeded | +0.915 |

At the 3-second cap, context-bound inference stopped at 5/10 mini-simulations and total process wall was 3.24s. At 6 seconds it completed all 10 simulations in 6.07s. At 12 seconds it also completed all 10; remaining time was spent in the move evaluation, which used the decision context. M539's unbound 3-second call instead ran all 10 inference simulations in 6.15s and process wall reached 6.34s. Thus the change propagates cancellation and bounds inference work; the observed move and LiftBits also changed with the remaining search budget, so this one position cannot establish a strength effect. `PosteriorComplete` refers to the inference result's completeness flag and did not indicate that all ten requested mini-simulations ran in the 3-second treatment.

## Integrity and reproduction

All 19 frozen hashes match; no production source changed. Raw output: `M-540_context_bound_inference_diagnostic.json`; audit: `M-540_integrity_audit.json`; preregistration and freeze are adjacent. Runner: `mitsake/scripts/m540_context_bound_inference_diagnostic.py`.

Next run the frozen 3-second treatment on the five existing diagnostic positions to assess variability in bounded posterior information. Those states remain opened discovery data. A fresh history cohort and playing-strength comparison are still required.
