# M636 runner correction amendment

**Date:** 2026-11-14. **Scope:** implementation/integrity correction only; the M636 hypothesis, simulator distributions, sample counts, primary metric, gates, and analysis remain unchanged.

## Failure and evidence handling

The first frozen run used seed block 6360001-6360009. Its cell-aggregation loop reused the variable name `key` for each metric name, overwriting the regime/gap cell key. Progress output consequently repeated `pilot_covariance` instead of identifying the cell. The run was stopped immediately when this was detected. It produced no raw NPZ, manifest, or analysis artifact. No regret/error outputs were printed, opened, or used to adjust the design. Treat the entire original seed block as spent and retired; do not retry or reconstruct it.

## Authorized correction and fresh block

The runner will use distinct `cell_key` and `metric_name` identifiers and log the completed regime/gap cell after aggregation. All nine required cell keys will be checked before output is marked complete, and the independent analyzer will reject missing/extra cells. No statistical or distribution code is changed. Corrected-run seeds are **6360010-6360018**, one seed per preregistered regime/gap cell in the same fixed order. These seeds have no shared simulation observations with the retired block. Freeze the corrected simulator, analyzer, original preregistration, this amendment, and slate before running. No additional retry/replacement block is allowed.

Before the corrected freeze, the aggregation path passed an excluded engineering smoke: 100 replicates in each of the nine cells using only seed 999-derived streams produced nine distinct cell keys, each with all eight expected metric arrays and exactly 100 rows. The smoke exposed no outcome summaries and was not used to tune the registered distributions or gates.

This is the research-diversity policy's correctness/data-integrity exception for formally completing the already registered Compute-allocation experiment. The family streak remains Belief-state = 2 until M636 is substantively disposed; its next substantive result will then establish Compute-allocation streak 1. No thresholds, treatment, control, replicate count, or outcome interpretation are relaxed.
