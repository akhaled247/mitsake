# M-376 results: full-rack bag-positive shared-world covariance

## Disposition

**The preregistered shared-world variance-reduction signal was observed on this diagnostic cohort.** This is not a strength result, an adaptive-stopping validation, or a confidence-sequence guarantee.

## Integrity and execution

- Frozen cohort: 40/40 M-357 `macondo-simming` games, seeds `20266639-20266678`, balanced seats, zero truncated games.
- M-310 passed after filtering with the recorded panel experiment identifier `M-376-observation`: 470 valid Mitsake search turns, 470/470 public unseen-multiset checks, zero privacy violations, and no excluded games.
- The first audit invocation mistakenly used `--experiment-id M-376`, which matched zero trace rows. It was an identifier-filter error, not a data-integrity defect. The failed audit is preserved as `M-310_live_data_audit_20266639_M376_wrong_id.json`; the corrected audit is `M-310_live_data_audit_20266639_M376.json`.
- The frozen analyzer selected 40 roots, one per game, and completed all 40. Each had 64 shared-world evaluations per candidate; sampled rack multisets numbered 61-64 per root. No roots were replaced or excluded.
- The analyzer was invoked twice accidentally while the first long-running process was still active. The duplicate process was stopped; one run completed and wrote the result below. Its input hashes match the frozen cohort files. No analysis parameters or input data changed.

## Frozen primary result

The median root fraction of candidate pairs with positive covariance and paired-difference variance below the independent-arm variance was **1.00** (40 roots; preregistered root bootstrap 95% interval `[1.00, 1.00]`; threshold `>0.5`). Across roots, the median fraction with positive covariance was also 1.00 (minimum 0.939). The mean paired-to-independent variance ratio per root had median 0.513 and mean 0.520 (range 0.300-0.805).

There were 40 complete roots and 64 worlds per root, 12 candidates per root, and 30,720 candidate-world evaluations. The median root evaluator time was 14.16 seconds (mean 16.74, range 10.14-32.78 seconds). These are fixed-world descriptive estimates from the existing depth-2 diagnostic.

## Interpretation and limitations

The result supports the mechanism that synchronizing opponent-rack/draw worlds can reduce pairwise return variance for the tested full-rack, bag-positive states and evaluator. It justifies an independent test of paired, sequential move identification as a follow-up. It does not establish calibrated stopping, lower wall-clock cost for choosing a move, improved move quality, or general playing strength. The broad return ranges (median within-root candidate-return span 174.07 points) also show substantial world sensitivity remains.

The observation panel score rate was 14/40 and mean spread was -18.625 (95% t interval `[-50.03, 12.78]`); this panel was collected for root telemetry and is not a preregistered engine-strength comparison. Do not interpret it as one.

## Reproduction

From `mitsake/`, run the corrected integrity gate first:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-376_paired_covariance_observation_20266639_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-376_paired_covariance_observation_20266639.jsonl --experiment-id M-376-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266639_M376.json
python scripts\m376_bag_positive_return_covariance.py --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-376_paired_covariance_observation_20266639_40games.json --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-376_paired_covariance_observation_20266639.jsonl --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266639_M376.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-376_bag_positive_return_covariance.json
```

Artifacts: frozen protocol `M-376_bag_positive_return_covariance_preregistration.md`; machine result `M-376_bag_positive_return_covariance.json`; panel `bench-external/M-376_paired_covariance_observation_20266639_40games.json`; trace `traces/M-376_paired_covariance_observation_20266639.jsonl`; corrected and failed audit JSON files above.

## Next experiment

Register a fresh-root diagnostic before consuming new seeds. Compare a paired sequential best-arm rule against a fixed-budget independent-world baseline at equal native evaluation budgets, using shared public-conditional worlds and complete independent holdout worlds to measure selection regret and compute. Preserve the exact current champion and use new roots; do not tune against M-376's observed candidate returns. Keep the experiment diagnostic until held-out move-quality and time results pass the existing gates.
