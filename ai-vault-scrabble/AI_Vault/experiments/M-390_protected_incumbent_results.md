# M-390 ? protected-incumbent diagnostic disposition

## Disposition

**Inconclusive; execution cap reached before any complete root.** The protected-incumbent comparison produced no paired holdout result. Do not interpret it as support or rejection of the method.

## Completion record

The frozen cohort contained 40 M-386 public roots. The runner recorded three per-root timeouts and then hit its two-hour analysis cap, leaving 37 roots not started. Complete roots: zero; the preregistered minimum was 30. No primary mean or interval exists. The M-310 audit passed and no game outcomes or hidden opponent racks were inputs. No root was retried or replaced.

Focused tests passed before the implementation freeze. The runner issues thousands of scalar native fixed-world evaluations per root, but the journal has no per-call timing. It therefore does not identify whether runtime came from evaluator tails, Python/native boundary overhead, or another cause. The per-root checks cannot interrupt an already blocking native call; the two-hour cap ended the run. Because no root completed, the protected-incumbent mechanism itself was not evaluated.

## Continuation

First instrument per-stage/per-call elapsed work and enforce a process-level hard timeout, because Python checks cannot interrupt a blocking PyO3 call. Then measure scalar/native-boundary cost. Prototype a batched diagnostic API only if profiling shows boundary overhead is material; preserve scalar output parity and deterministic per-pair seeds. Preregister a bounded protected-incumbent comparison only after the 30-root floor is demonstrably feasible.

## Artifacts

Frozen preregistration and implementation, focused tests, incomplete raw result, progress journal, and `M-390_protected_incumbent_analysis.json` are preserved. No seeds or strength evidence.
