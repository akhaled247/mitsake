# M-434 results: cohort collection cap failure

## Disposition

**Collection failed; the complete reserved seed block is retired.** The frozen M434 run stopped during its first five-game training batch. One game completed; a second game had started but did not complete. The batch wrote 15 public decision rows and ended with `wall_cap`. The batch manifest recorded 34,573.723 seconds against the 3,600-second cap; the aggregate runner recorded 34,576.495 seconds against the 14,400-second total cap. Only the training batch was attempted. No validation data or test split was accessed.

Per preregistration, any batch or total-cap failure retires all seeds 20267285–20267379. No retry, replacement, partial training analysis, public audit, or move-level outcome analysis was performed. The partial trace and manifests are retained unchanged for diagnosis. The M431 candidate remains opt-in/default-off; champion and EX-182 are unchanged.

## Diagnosis

The collector checks its wall deadline between agent turns and bounds each Macondo helper invocation using the remaining batch time. The failed run stayed inside one game/agent call long enough that these cooperative checks did not regain control near the registered deadline. The large difference between the intended one-hour cap and recorded elapsed time is consistent with the host being suspended or a call failing to return promptly; the available manifests do not distinguish those causes. Treat this as a runtime-control failure, not an algorithm result.

Before another long collection, add and validate an outer process-tree watchdog and a Windows execution-state request that prevents idle sleep during the run. A fresh cohort must use new seeds and the same public eligibility/outcome gates.

## Artifacts and reproduction

- Preregistration: `M-434_high-branching_cohort_sizing_preregistration.md`
- Implementation freeze: `M-434_implementation_freeze.json`
- Aggregate manifest: `M-434_collection_manifest.json`
- Training batch manifest: `M-434_training-01_manifest.json`
- Partial public trace: `traces/M-434_training-01.jsonl`
- Collector/audit source: `mitsake/scripts/m434_high_branching_endgame_corpus.py`, `mitsake/scripts/m434_high_branching_public_audit.py`
- No audit or analysis command was run because the registered collection failed.

## Hashes

- Aggregate manifest: `c3254afd31de5b7e3ac9cc9b5893352009923d2a59715435be04efb22595027d`
- Training batch manifest: `6aec26389bebd91b214ec70f30b5120df0f84528c9d77439b17256834ccbb7fc`
- Partial trace: `d60c7de5d00794798d48a935166276d01e8c00fb73765560bcdae074a8c4eb62`
- Pre-collection freeze: `fefea3021fa39031de469ec9db0e546ce8a9afa7a143ebcb551ac9b8e121a89f`
