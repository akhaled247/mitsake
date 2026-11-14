# M-414 independent-stream paired knowledge-gradient results

## Preregistered outcome

M-310 passed on all 10 fresh Macondo v0.13.8 `macondo-simming` observation games (seeds 20267145?20267154): 237 trace rows, 117 valid search turns and unseen-tile checks, zero exclusions, and zero privacy violations. The frozen selector produced 30 roots (10 per phase), each with 12 candidates. The panel itself had zero truncated games. Match outcomes were excluded from root selection and candidate scoring.

All 30 roots completed. Each method received exactly 96 discovery evaluations per root; all 128 holdout worlds retained vectors of 12 candidate values. Every root finished under the preregistered 240-second cap (min 29.47s, max 201.84s); summed root runtime was 1630.20s, within the 1,800-second whole-run cap.

Primary contrast was independent-start KG minus common-start KG holdout regret. It was **+2.710 points**, with game-cluster bootstrap 95% interval **[+1.281, +4.214]**. Positive values mean independent-start KG selected worse moves. The preregistered gate (mean <= -1 and upper interval <0) failed in the opposite direction; the initialization-coupling hypothesis is falsified for this treatment on this position distribution.

## Holdout regret by method

| Method | Overall mean | Early | Middle | Late | Oracle matches |
|---|---:|---:|---:|---:|---:|
| independent_uniform | 4.872 | 2.414 | 5.786 | 6.416 | 5/30 |
| kg_common_start | 1.764 | 3.212 | 1.217 | 0.863 | 18/30 |
| kg_independent_start | 4.474 | 3.610 | 6.440 | 3.372 | 11/30 |
| paired_sequential | 1.724 | 1.643 | 3.530 | 0.000 | 21/30 |
| paired_uniform | 3.472 | 3.216 | 5.634 | 1.567 | 14/30 |

Independent-start KG had notably higher regret in the middle phase. These phase means are descriptive; the only registered inferential contrast is the overall paired primary contrast. The paired-sequential selector is an exploratory comparator here, not a promotion decision.

## Interpretation and disposition

The independent per-challenger warm starts did not reduce cross-candidate dependence enough to improve move identification. They substantially worsened the registered primary endpoint. This does not establish why: independent streams may discard useful common-random-number cancellation, and the two-observation pooled-variance KG approximation may misallocate under heterogeneous or skewed return distributions. The common-start KG and paired-sequential overall means were close on this cohort, but no registered test compared them as the primary claim.

Reject this independent-start initialization change. Do not tune it on these positions, promote any allocator, or infer competitive playing strength. The result is a move-identification diagnostic on fresh public positions only; champion, production defaults, M-380/M-407 no-go findings, and EX-182 gates are unchanged.

## Reproduction and artifacts

From `mitsake/`, run the commands in the preregistration. The full result JSON retains all root-level per-world candidate vectors; the progress JSONL preserves the pre-analysis root roster and root-by-root records. The analysis freeze packages the roster and hashes for provenance.

- Preregistration: `M-414_independent_stream_knowledge_gradient_preregistration.md`
- Source/input freeze: `M-414_implementation_freeze.json`
- Pre-analysis roster manifest: first line of `M-414_independent_stream_knowledge_gradient_results.json.progress.jsonl`
- Completed results: `M-414_independent_stream_knowledge_gradient_results.json`
- Post-run verification freeze: `M-414_analysis_freeze.json`
- Panel, trace, M310 audit and runner: paths recorded in `M-414_analysis_manifest.json`

No benchmark threshold or promotion gate changed.
