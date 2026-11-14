# M-388 ? candidate-support diagnostic disposition

## Disposition

**Inconclusive; execution-feasibility failure.** No candidate-support estimate was produced. The frozen design required at least 30 complete roots, but its first root exceeded the 120-second cap. No root was retried and no statistic was computed.

## What happened

The registered wide arm had 48 candidates and the holdout evaluated all 48 on 256 worlds: 12,288 native fixed-world evaluations per root, plus 192 discovery calls. On the first root, the 120-second deadline expired during evaluation. Root 2 had started when the run was stopped; its progress record is marked interrupted. Roots 3?40 were not started.

M-387's comparable root 40 required 6,912 evaluator calls and took 181.936 seconds. That establishes that the M-388 per-root cap was too small for its frozen holdout, before a minimum-size cohort could be collected. This is a design/compute mismatch, not evidence for or against the candidate-support hypothesis. The registered protocol, thresholds, and freeze were not changed.

## Next experiment

Register a smaller independent holdout before any new evaluator calls, retaining the 12-versus-48 equal-budget selector comparison. Target 64 shared holdout worlds (3,072 calls) plus 192 discovery calls per root, with a 120-second cap. Treat the reduced holdout precision as a limitation and keep the same minimum 30 complete-root criterion. Use only the frozen public trace and integrity audit; no panel outcomes or hidden racks.

## Artifacts

The frozen preregistration, implementation freeze, runner, tests, partial progress journal, and this disposition are preserved. No seed was used, no primary interval exists, and no strength inference is possible.
