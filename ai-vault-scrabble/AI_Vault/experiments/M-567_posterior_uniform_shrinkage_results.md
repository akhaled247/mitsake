# M567 results: fixed uniform shrinkage of rack posterior

**Disposition:** inconclusive under the preregistered support rule. The estimated direction favors the fixed blend, but the game-cluster interval includes zero. No strength or production inference.

## Cohort and integrity

- 20/20 fresh NWL23 games completed with no truncations, seeds 20269838-20269857, against Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context.
- Exact transition replay verified all 20 terminal games and 495 turn rows, including board, score, bag, rack sizes, and true Macondo racks recorded only post-choice. Mitsake rack-leak checks passed.
- The frozen selector found 20 eligible states, one per game, above the 15-state minimum.
- All 30 pre-run hashes were verified before collection. The first analyzer stopped before metrics because its T4-only helper returned the wrong shape. The corrected analyzer differs from the pre-run source hash; reversing the documented return-shape and freeze-path edits reproduces the frozen digest exactly. The 7-file corrected analysis amendment freeze matched 7/7 before metrics. Full audit: `M-567_integrity_audit.json`.

## Primary result

Mean paired `Brier(0.5*T4 + 0.5*uniform) - Brier(T4)` was **-0.00007190**. The 20,000-replicate game bootstrap 95% CI (seed 567) was **[-0.00020742, +0.00004705]**. It crosses zero and fails the preregistered support gate (upper bound < -0.00001); the result is inconclusive, not a confirmed improvement.

Mean Brier was 0.00403106 for the blend, 0.00410295 for raw T4, and 0.00410325 for uniform. The blend beat uniform by 0.00007220 descriptively in this cohort. T4 inference updated in 18/20 states; operational uniform fallback was retained for the other two. Mean T4 inference time was 401.7ms under the 500ms cap.

## Interpretation and next experiment

M566 found uniform slightly better than T4. On fresh M567 states, raw T4 and uniform were nearly tied, while their fixed half-mixture had a favorable mean against both. Sampling uncertainty remains too wide to establish the blend gain. This cohort shift cautions against tuning one global temperature or mixture from pooled point estimates.

M568 will independently test the same fixed half-mixture against raw T4 on 40 new games, without pooling outcomes for the primary result or changing the threshold. No production default or champion change follows this diagnostic.

## Reproduction

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake/scripts/m567_posterior_uniform_shrinkage.py
```

Raw output: `M-567_choice_likelihood_rack_brier_results.json`. The corrected analysis is frozen in `M-567_analysis_amendment_freeze.json`; the original freeze and correction note remain preserved.
