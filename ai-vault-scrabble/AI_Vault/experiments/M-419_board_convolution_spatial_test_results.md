# M-419 results — board-convolution spatial predictor

## Frozen evaluation and disposition

M-419 fit the preregistered 15,457-parameter spatial CNN on M-417 training only and evaluated it once on the sealed 15-game M-417 test split. The runner did not open M-417 validation. Test data is now **retired** and must not be reused for tuning or another evaluation.

The model was better than the constant baseline on the primary metric, but the preregistered effect-size gate failed. This is a small predictive signal on one test cohort, not a playing-strength result.

## Sample and integrity

- Training: 708 rows, 647 usable transitions, 60 game groups.
- Test: 188 rows, 170 usable transitions, 15 game groups.
- Model: two 16-channel 3×3 convolutions with per-square logits; 91 public-information planes; eight D4 training augmentations; 15,457 parameters.
- Out-of-pool transitions skipped: one training, three test.
- The frozen runner verified every training trace against its registered hash and every test trace against its batch manifest; all batches and games were complete, game groups were disjoint, and action/board transition checks passed.

## Primary result

Test game-macro Brier difference (CNN minus training-prevalence constant): **−0.00014535**. Game-cluster bootstrap 95% interval: **[−0.00016789, −0.00012397]** across 15 test game groups.

The interval is below zero, but the preregistered gate required a mean difference of at most −0.002 as well as an upper endpoint below zero. The observed mean is about fourteen times smaller in magnitude than the required practical threshold, so the registered gate failed. No alternative metric or threshold is applied.

## Interpretation

The spatial CNN extracted a small amount of generalizable next-opponent-placement information from public board, tile-count, rack, and premium geometry. The 91-plane nonlinear representation outperformed a constant prevalence predictor on this held-out set, while the M-418 linear model did not show a comparable validation signal. Those cohorts differ, so the two estimates are not a direct paired model comparison.

The effect is too small to establish a useful learned evaluator component. The external report's large strength result used a shared transformer/value representation, four spatial heads, and tens of millions of positions. M-419 used one occupancy head and only hundreds of independent game-position examples. It neither replicates nor contradicts that result.

## Sources and code provenance

The transfer mechanism and source limitations are recorded in the [M-419 preregistration](M-419_board_convolution_spatial_test_preregistration.md). Del Solar's report is author-reported. Macondo's public training files were read from `master` on 2026-11-11; the retrieved raw files exposed no commit. No external code, model weights, or data were copied into Mitsake.

## Artifacts and stop

Artifacts: `M-419_board_convolution_spatial_test_preregistration.md`, `M-419_implementation_freeze.json`, `M-419_board_convolution_spatial_test_results.json`, `mitsake/scripts/m419_board_convolution_spatial_test.py`, and the analysis manifest.

M-419 is complete. Do not rerun on M-417 test or integrate the CNN. Any next signal study requires a new preregistered dataset or a genuinely new held-out cohort. No engine, default, champion, EX-182, ladder, or playing-strength status changed.
