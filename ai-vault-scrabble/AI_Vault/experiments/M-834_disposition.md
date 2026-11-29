# M834 disposition: opening-regime transfer gate failed

**Date:** 2026-11-22. **Primary family:** Compute allocation, sampling, and metareasoning. **Status:** completed opening-only transfer diagnostic; registered gate failed. No strength inference.

## Attempts and integrity

The first two attempts stopped at resource gates and their entire seed frames were retired. Attempt 01 exceeded its 130-second cap while evaluating root 0. Attempt 02 checkpointed two roots, then stopped when root 1 required 302.009 seconds against a 250-second cap; no cohort aggregate was run. Their partial metrics are preserved but were not used in M834's final analysis.

Attempt 03 used fresh seeds 8340301-8340311 and captured eight initial-turn roots with an empty board and exactly two unseen blanks. All roots had active strata `{0,1,2}`. The frozen M832 adaptive rule and M831 fixed `{54,9,1}` control each consumed 64 estimator worlds per replicate, with three paired replicates per root and 256 independent reference worlds. Correctness, deterministic selector, exact-probability, public-state immutability, legal support, and finite-value checks passed. Eight progress rows and all final manifest hashes validate. Runtime was 1,885.94 seconds of the 3,600-second cap; slowest root was 295.74 seconds of 500.

## Results

| Measure | Result | Gate |
| --- | --- | --- |
| Aggregate held-out centered contrast-MSE reduction | **-0.668%** (adaptive MSE 33.9298; fixed 33.7047) | Failed 10% improvement threshold |
| Roots with lower adaptive MSE | **3/8** | Failed 6/8 threshold |
| Roots with worse adaptive reference regret | **0/8** | Passed <=3/8 safeguard |
| Root-cluster bootstrap interval for fixed-minus-adaptive MSE | **[-0.254, +0.248]** | Includes zero |

The adaptive estimator's MSE was lower on three roots and higher on five. Mean reference regret was unchanged on seven roots and 0.178 points lower on one. The small root-level interval is descriptive and does not establish harm or benefit.

## Scientific disposition

The M832 synthetic effect did not transfer to this opening-root cohort, even when all three blank strata were active. Together with M833's late-draw result, close the exact M832 bonus-4 allocation for the tested M736 depth-two kernel; do not tune it or reuse any M833/M834 root or world stream. The synthetic generator likely represented an aligned heteroscedastic structure that is uncommon or not decision-relevant in real evaluator action vectors. No engine integration, default/champion change, Macondo comparison, or playing-strength claim follows.

**Registered secondary-metric omission:** M834 preregistered actual within-stratum action-contrast dispersion as a secondary diagnostic, but the runner persisted adaptive counts and primary outcomes without storing or summarizing that dispersion. Do not rerun on the same worlds to fill this gap; record it as a reporting deviation. It does not change the primary registered gate result.

## Reproduction

The completed run was `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m834_opening_adaptive_strata_v03.py`. Attempt records/manifests preserve the prior resource stops. The authoritative complete artifacts are `M-834_source_freeze_v03.json`, `M-834_positions_v03.json`, `M-834_progress_v03.jsonl`, `M-834_results_v03.json`, telemetry, and `M-834_manifest_v03.json`.
