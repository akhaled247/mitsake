# M530 preregistration: prospective rack-posterior calibration replication

**Date:** 2026-11-13. **Class:** fresh-game mechanism replication; no strength or promotion inference.

## Hypothesis

On fresh Macondo v0.13.9 `SIMMING_BOT` games, the M529-selected softmax temperature **6.0** gives a better tile-composition prediction of the hidden opponent rack than both fixed temperature 3.0 and uniform unseen-tile proportions. M528 rejected the temperature-3 posterior on retrospective M527 traces; M529 selected 6.0 in all five seed-grouped folds and reduced held-out Brier by 4.4% vs fixed 3.0, but remained 2.3% worse than uniform. M530 tests whether the selected setting generalizes prospectively and beats the no-inference baseline.

## Frozen procedure

- Collect one fresh game on each NWL23 seed **20269678-20269697**: 20 games against pinned Macondo v0.13.9 `SIMMING_BOT`, both engines at 3.0s decision contexts. Mitsake uses frozen EX-182 search with 3,000ms rollout cap/total deadline and 750ms reserve. Macondo helper, model/data, deterministic master seed, and one simulation thread are frozen. No retries/replacements/pooling.
- Record complete per-turn public traces and only the acting Mitsake rack in its own turn row. Do not write or pass the true Macondo rack to the predictor.
- Replay all 20 games from their seeds and recorded moves; require exact board, score, bag count, rack sizes, and Mitsake acting-rack parity before evaluating any prediction. Abort a game on mismatch.
- On every structurally eligible Mitsake turn with a previous own play and intervening opponent action, evaluate posterior temperatures **3.0 and 6.0** with the same seed-specific 64 proposal racks, native batch softmax, 500ms inference budget, and batch size 64. Predict first; only then read the reconstructed actual opponent rack as an offline label. Fallbacks predict uniform.
- Primary metric: mean rack tile-proportion Brier score, averaged within game then equally across the 20 games. Compare temperature 6.0 with uniform. Secondary: temperature 6.0 vs 3.0, by bag-count phase, update/fallback rate, and inference latency. Bootstrap 20 game clusters 10,000 times with RNG seed 5300001. Maximum combined collection and analysis wall time: 7,200s.

## Integrity and decision gates

Require 20/20 completed games, exact seed set, zero helper failures/truncations, zero Mitsake deadline overruns, Macondo median decision time >=2,500ms, all frozen hashes matching, exact replay parity, and at least 80 eligible posterior turns.

The prospective calibration gate passes only if temperature 6.0 reduces mean Brier versus uniform by at least 1%, the 95% game-cluster bootstrap upper endpoint for (temperature-6 minus uniform) Brier is below zero, and at least 12/20 games favor temperature 6.0. Also report whether temperature 6.0 improves on 3.0; this comparison is secondary. Failure closes temperature-only recalibration. Passing supports a separate prospective strength experiment only after full-search integration and its own freeze; it does not show better move choice or playing strength. No defaults or champion changes.

## Source transfer

Macondo v0.13.9's [`taufit`](https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/taufit) fits a softmax temperature from actual chosen moves and shallow-simulation candidate logits, using true racks from completed games. M529 tested temperature on Mitsake's static likelihood features; M530 asks whether its selected setting generalizes to fresh actual rack labels. No external code is copied.

## Artifacts

- Collector: `mitsake/scripts/m530_fresh_rack_calibration_collection.py`
- Replay/calibration analyzer: `mitsake/scripts/m530_fresh_rack_posterior_calibration.py`
- Freeze: `M-530_implementation_freeze.json`
