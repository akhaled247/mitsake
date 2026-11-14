# M529 preregistration: cross-validated temperature for rack posterior calibration

**Date:** 2026-11-13. **Class:** retrospective nested calibration diagnostic on opened development games; no strength inference.

## Hypothesis

M528 found the current 64-particle, temperature-3 one-step softmax rack posterior 7.1% worse than uniform on actual Macondo rack composition. The failure may reflect a temperature mismatch rather than the ranking of candidate racks: a temperature selected on other seed groups could improve held-out tile Brier score. Richards/Amir and Macondo's own calibration tools motivate the mechanism, but do not establish transfer. Macondo v0.13.9 `taufit` estimates a softmax temperature by maximum likelihood from actual selected moves and shallow-simulation logits; the current M528 predictor instead uses a fixed temperature and static move likelihoods.

## Frozen design

- Reuse all 232 structurally eligible states from the two M527 arms, reconstructed from all 20 recorded games. The initial M528 run is invalid and excluded; use only the corrected retry1 replay bookkeeping.
- Evaluate temperatures **1.0, 3.0, and 6.0** with 64 particles, the same per-state PRNG seed across temperatures, normalized batch softmax, native deadline-aware likelihood, 500ms inference limit, and batch size 64. Any timeout/fallback uses the uniform rack prediction for that temperature.
- Group by the ten common seed values. Five fixed folds are formed by sorted seed order modulo five, so each fold holds out two seeds (both M527 arms); for each fold, select the temperature with lowest mean training tile Brier, ties resolved in favor of 3.0. Evaluate only on that fold's two held-out seed groups.
- Primary: five-fold held-out posterior Brier minus fixed-3.0 Brier, aggregated equally by held-out seed group. Also report selected temperatures, uniform baseline, update/fallback rate, bag phase, and runtime. Maximum wall time 300s. All posterior predictions are computed before reading actual rack labels for scoring.

## Gate and interpretation

A calibration signal requires at least 80 eligible states across all 20 traces, selected temperature improves held-out Brier in at least 4/5 folds, and equal-seed held-out relative Brier reduction versus fixed 3.0 is at least 2%. If the gate fails, reject temperature-only recalibration on this cohort and do not tune additional temperatures or reuse these states. A pass supports only a prospective fresh-game calibration replication, not a strength panel. No production parameter or default changes.

## External source

Macondo v0.13.9's documented [`cmd/taufit`](https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/taufit) extracts the opponent's true rack from finished games, reruns the shallow two-ply sim on each actual decision, records candidate log-odds and the selected move, then fits a softmax temperature by maximum likelihood; its docs state BestBot's actual policy uses five-ply simulations. This is source-level evidence for separating model ranking from temperature calibration. No Macondo source or code is copied; the experiment uses Mitsake's posterior and Brier objective.

## Artifacts

- Runner: `mitsake/scripts/m529_softmax_rack_posterior_temperature_cv.py`
- Inputs: corrected M528 retry1 replay, M527 control/treatment trace panels
- Freeze: `M-529_implementation_freeze.json`
