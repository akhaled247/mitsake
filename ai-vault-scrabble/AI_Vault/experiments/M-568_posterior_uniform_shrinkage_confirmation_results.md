# M568 results: independent confirmation of posterior shrinkage

**Disposition:** fixed shrinkage improved composition Brier over raw T4 under the preregistered gate. Uniform still scored better than the blend. This confirms a relative calibration gain only, not useful posterior information over the prior and not playing strength.

## Cohort and integrity

- 40/40 fresh NWL23 games completed without truncation, seeds 20269858-20269897, Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context.
- Exact transition replay passed for 40 terminal games and 1,023 turn rows. Board, scores, bag, rack sizes, and post-choice Macondo racks were checked; no hidden rack was exposed to Mitsake.
- The frozen selector found 39 eligible states, one per game, above the preregistered minimum of 30.
- All 30 pre-run hashes matched before collection. The original analyzer then stopped before replay because it referenced a 20-game stream filename. The corrected path is recorded in the analysis amendment; reversing that edit reproduces the frozen source hash. All 7 corrected analysis-freeze hashes passed before execution.

## Primary result

Mean paired `Brier(0.5*T4 + 0.5*uniform) - Brier(T4)` was **-0.00025412**. The 20,000-replicate game bootstrap 95% CI (seed 568) was **[-0.00033817, -0.00017342]**. This passes the preregistered support rule (upper bound < -0.00001).

Mean Brier was 0.00380790 for the blend, 0.00406202 for raw T4, and **0.00369314 for uniform**. The blend remained worse than uniform by 0.00011476. T4 inference updated in 36/39 states; uniform fallback was used operationally in the others. Mean inference time was 363.8ms under the 500ms cap.

## Interpretation and next test

M567 was inconclusive with a favorable point estimate; M568 independently confirms that half-shrinkage improves on raw T4 in this selected cohort. However, M566 and M568 both place uniform ahead of the history-conditioned posterior variants, while M567 descriptively favored the blend. This is evidence that shrinkage repairs part of the T4 error, but not that action history improves rack-composition prediction over the prior.

M569 will directly compare the fixed blend against uniform on a new 40-game cohort. This tests whether the posterior contributes composition information at all, without changing blend weight or analysis threshold. No production or champion change follows.

## Reproduction

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake/scripts/m568_posterior_uniform_shrinkage_confirmation.py
```

Raw output: `M-568_choice_likelihood_rack_brier_results.json`. Corrected analysis inputs are frozen in `M-568_analysis_amendment_freeze.json`.
