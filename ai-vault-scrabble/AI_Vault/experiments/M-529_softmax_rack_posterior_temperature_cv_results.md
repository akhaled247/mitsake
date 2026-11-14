# M529 cross-validated rack-posterior temperature results

**Status:** `DEVELOPMENT_SIGNAL`. Retrospective calibration diagnostic; no move-strength inference.

- Replayed games: 20/20; eligible states: 232; 10 seed groups in five fixed folds.
- Fixed temperature 3.0 held-out Brier: 0.003524.
- Cross-validated selected temperature held-out Brier: 0.003367; relative reduction +4.44%.
- Folds improved vs fixed 3.0: 5/5; selected temperatures: {'6.0': 5}.
- Uniform held-out Brier: 0.003291; posterior update rates: {'1.0': 0.8491379310344828, '3.0': 0.8405172413793104, '6.0': 0.8405172413793104}.
- Posterior latency median/p90: 146.9/417.2ms; wall 134.2s.

M527 games were already opened for clock results; any positive signal only supports prospective fresh-game calibration. No temperature is adopted. Raw per-turn predictions are in `M-529_softmax_rack_posterior_temperature_cv.json`.
