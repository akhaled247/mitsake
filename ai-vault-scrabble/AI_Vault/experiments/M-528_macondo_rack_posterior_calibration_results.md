# M528 Macondo rack-posterior calibration results

**Status:** `NO_DEVELOPMENT_SIGNAL`. Retrospective development diagnostic; no move-strength inference.

- Replayed games: 20/20; eligible states: 242 across 20 game traces.
- Uniform / posterior mean Brier: 0.003279 / 0.003279.
- Relative Brier reduction: +0.00%; posterior-minus-uniform seed bootstrap 95% CI [+0.000000, +0.000000].
- Seeds where posterior Brier was lower: 0/10.
- Posterior updates completed: 0.0%; fallback counts: {'seat_changed': 242}.
- Posterior latency median/p90: 0.0/0.0ms; wall 1.9s.

M527 games were already opened for the clock study; any positive result only supports a prospective, fresh-game calibration replication. Actual racks were used only as offline labels after prediction. Raw per-turn predictions are in `M-528_macondo_rack_posterior_calibration.json`.
