# M566 results: calibrated choice likelihood and hidden-rack composition

**Disposition:** preregistered T4-vs-T3 Brier support gate passed. This is a rack-composition calibration result for one Macondo policy and the selected state distribution; it is not a playing-strength result.

## Cohort and integrity

- Macondo v0.13.9 SIMMING_BOT, fixed 12-second context; seeds 20269818-20269837.
- 20/20 games completed with no truncations. Transition replay verified all 20 terminal games and 517 turn rows, including scores, boards, bag counts, rack sizes, and Macondo's post-choice rack telemetry. Mitsake rack leakage checks passed.
- The preregistered first-eligible selector found **19 states**, one per game; the 15-state minimum was met. The twentieth game had no eligible state.
- Analysis inputs were frozen before posterior metrics. The analyzer replayed the games before selecting states, checked the minimum before calculating posterior metrics, and reconstructed the hidden rack label only after predictions.

## Primary result

Mean paired `Brier(T4) - Brier(T3)` was **-0.00009654** over 19 states. The 20,000-replicate game bootstrap 95% CI was **[-0.00020887, -0.00001381]** (seed 566). This passes the preregistered support rule that the upper bound be below -0.00001.

Mean Brier was 0.00452687 for T3, 0.00443033 for T4, and **0.00438552 for the uniform unseen-tile baseline**. Thus T4 improved on T3 but remained worse than uniform by 0.00004481 on average. Both posterior settings updated successfully in 15/19 states; fallback behavior was included operationally as uniform. Mean measured inference time was 453.6ms (T3) and 348.5ms (T4) under the 500ms cap.

## Interpretation and next test

The fixed action-choice calibration result from M565 transfers partially: increasing posterior temperature from 3 to 4 improved composition Brier. Yet the posterior still did not beat uniform. The evidence supports a relative temperature adjustment, while challenging the premise that the current history-conditioned update adds useful rack-composition information under this budget. M530's earlier finding that temperature 6 did not beat uniform remains consistent with that distinction.

Next hypothesis: the T4 likelihood update carries some signal but is too influential or too particle-noisy; shrink its predicted tile-composition distribution toward uniform. Test a fixed 50:50 blend against unblended T4 on a fresh cohort with identical inference and selection settings. This is a diagnostic only; do not change defaults or champion absent a separate promotion path.

## Reproduction

From the repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake/scripts/m566_choice_likelihood_rack_brier.py
```

The analyzer's output is `M-566_choice_likelihood_rack_brier_results.json`. Frozen inputs are listed in `M-566_analysis_freeze.json`; pre-run sources and environment are in `M-566_implementation_freeze.json`.
