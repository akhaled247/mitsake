# M530 prospective rack-posterior calibration results

**Status:** `CALIBRATION_GATE_FAILED`. Calibration diagnostic only; no move-strength inference.

- Replay: 20/20 exact games; 230 eligible states; Macondo median decision 3096.5ms.
- Game-equal Brier: uniform 0.003313; τ=3 0.003384; τ=6 0.003325.
- τ=6 minus uniform: +0.000013, game-cluster bootstrap 95% CI [-0.000039, +0.000058]; relative reduction -0.39%; games favoring τ=6: 5/20.
- τ=6 minus τ=3 mean Brier: -0.000059; updates {'3.0': 0.8391304347826087, '6.0': 0.8347826086956521}; posterior latency median/p90 200.6/515.5ms.

The preregistered gate requires at least 1% Brier reduction vs uniform, bootstrap upper endpoint below zero, and at least 12/20 games favoring τ=6. No temperature or engine default is adopted. Raw predictions are in `M-530_calibration.json`.
