# M713 pre-data freeze retry amendment

The first implementation freeze is invalidated before any registered seed invocation or collection. During a source-level prior-work note, a frozen slate file changed and its recorded hash no longer matched. No experimental observations were opened and no thresholds, methods, cohort definitions, or seed frames changed. The first freeze is retained as an invalid archival artifact.

Retry1 uses the same preregistered protocol, candidate count, world budgets, cohort frames, metrics, and gates. It freezes the finalized collector, runner, analyzer, source audit, runtime and native extension under `M-713_implementation_freeze_retry1.json`. Both split scripts require that retry1 freeze. The original seed frames remain uninvoked and are eligible for reservation only after retry1 integrity verification.
