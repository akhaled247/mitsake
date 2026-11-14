# M528 Macondo rack-posterior calibration results

**Status:** `NO_DEVELOPMENT_SIGNAL`. Retrospective development diagnostic; no move-strength inference.

- Replayed games: 20/20; eligible states: 232 across 20 game traces.
- Uniform / posterior mean Brier: 0.003262 / 0.003495.
- Relative Brier reduction: -7.12%; posterior-minus-uniform seed bootstrap 95% CI [+0.000134, +0.000324].
- Seeds where posterior Brier was lower: 1/10.
- Posterior updates completed: 84.5%; fallback counts: {'inference_budget_exhausted': 18, 'no_observed_opponent_play': 13, 'own_action_not_play': 5}.
- Posterior latency median/p90: 149.5/419.1ms; wall 47.6s.

M527 games were already opened for the clock study; any positive result only supports a prospective, fresh-game calibration replication. Actual racks were used only as offline labels after prediction. Raw per-turn predictions are in `M-528_macondo_rack_posterior_calibration.json`.
