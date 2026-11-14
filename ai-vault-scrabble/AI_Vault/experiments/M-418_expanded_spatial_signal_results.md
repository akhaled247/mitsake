# M-418 results — expanded-corpus spatial predictor

## Frozen question and disposition

M-418 repeated the M-416 compact spatial occupancy model without tuning, using M-417's fresh 60-game training split and 15-game validation split. It did **not** meet the registered feasibility-signal gate. No test data or game outcomes were used; this is not a strength result.

## Integrity and sample

The frozen runner rechecked all 15 training/validation trace hashes against both the M-417 audit and batch manifests. It verified complete games, teacher configuration, row counts, disjoint train/validation keys, legal selected placements from the recorded own rack, and exact in-pool action identity. All minimum sample gates passed.

- Training: 708 decision rows, 647 usable transitions, 60 game groups.
- Validation: 179 decision rows, 161 usable transitions, 15 game groups.
- Training target prevalence: 0.01827237.
- Out-of-pool transitions skipped: 1 training, 3 validation.

## Result

Primary model-minus-constant game-macro Brier difference: **−0.00001686**. The game-cluster bootstrap 95% interval was **[−0.00008491, +0.00005488]**. The frozen gate required a mean at or below −0.002 and a 95% upper endpoint below zero; neither condition passed.

The estimate is close to zero with a narrow interval for this metric and these game groups. Increasing the compact model's training data from 204 to 647 transitions did not reveal a useful spatial signal. This weakens the “small sample alone” explanation for M-416's null result, but it does not falsify spatial supervision in a larger shared representation, with richer public-state features, or with winner-conditioned targets.

## External mechanism and next falsifiable direction

Macondo's reported gain came from dense square heads sharing a transformer representation with a game-value objective, trained on tens of millions of positions. M-416/M-418 instead fit a ten-feature linear head in isolation on hundreds of positions, so they do not test whether auxiliary spatial gradients improve a value representation. The next high-information experiment is a small spatial convolutional predictor using the full public board/tile-count planes, fitted only on M-417 training and evaluated once on the still-sealed M-417 test groups under a separate freeze. It would test whether local word geometry and tile-composition interactions explain the linear null; it would remain a prediction experiment, not a playing-strength claim.

## Reproduction and artifacts

Run once with:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m418_expanded_spatial_signal.py
```

Artifacts: `M-418_expanded_spatial_signal_preregistration.md`, `M-418_implementation_freeze.json`, `M-418_expanded_spatial_signal_results.json`, and `mitsake/scripts/m418_expanded_spatial_signal.py`. Test data remained sealed. No model deployment or engine/champion/default/EX-182 change.
