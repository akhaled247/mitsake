# M641 preregistration: independent leave-value action-likelihood replication

**Date:** 2026-11-15. **Primary family:** Data, opponent characterization, empirical behavioral models. **Family streak:** 2 (M640 then M641). **Class:** independent action-prediction replication; not a playing-strength experiment.

## Hypothesis

On high-bag NWL23 Macondo v0.13.9 `SIMMING_BOT` decisions, the fixed M640 coefficient gamma=1.25 in `softmax((score + gamma * leave_value)/6)` predicts Macondo's chosen legal play better than the gamma=1 baseline, with a game-equal mean gain of at least 0.02 nats/play and a game-cluster 95% bootstrap interval whose lower endpoint is above zero.

This is a fixed-coefficient replication. Do not refit gamma, alter temperature, filter by result, or use M640 outcomes to tune the model. M640's development and confirmation data remain excluded.

## Frozen procedure

- Collect exactly 80 fresh games on NWL23 against pinned Macondo v0.13.9 `SIMMING_BOT`, seeds 20271063-20271142, one thread, 12-second helper context, same 16-ply/game cap and M640 search context (12 candidates, 8 trials, depth 2, 1,200ms rollout cap, `equity_score_union`, max-score reply, legacy utility).
- Record full turn telemetry and Macondo's actual acting rack for offline legal-move replay, as in M640. Prediction scoring includes only Macondo legal plays with pre-action bag count >=10. No rack labels are inputs to the prediction likelihood beyond the observed acting rack required to reconstruct legal alternatives.
- Treatment is fixed gamma=1.25; baseline is gamma=1.0 (equity softmax); both use temperature 6. Reuse the M640 definitions of equal-game mean gain, legal-move replay, NWL23 KLv2 identity, and game-cluster percentile bootstrap. Freeze bootstrap seed 64150001 and 20,000 resamples before collection.
- Analyze the one 80-game block once. No interim outcome inspection or optional stopping. Hard collection cap 7,200 seconds; any helper failure, panic, corruption, or cap hit retires the entire block, with no replacement, retry, or pooling.

## Gates and interpretation

Integrity is a hard gate: exact seed/game/turn coverage, unique legal replay, tile/rack conservation, KLv2 `equity == score + leave_value`, no search-rack leakage, and frozen source/runtime hashes must pass. Support requires >=100 eligible plays across >=15 distinct games. The registered predictive gain passes only if support passes, the equal-game mean is >=+0.02 nats/play, and the 95% game-cluster bootstrap lower endpoint is >0. The hypothesis is falsified for this registered population only if support/integrity pass and the upper endpoint is <=0. Otherwise report inconclusive/infeasible. Do not change these gates after observing data.

Even a pass establishes action prediction only. It does not establish improved rack posterior calibration, move choice, general playing strength, or transfer to other opponents. No production integration, default/champion/EX-182 change, or promotion follows. M642 must use a primary family different from Data/opponent characterization.

## Provenance and reproduction

The fitted value gamma=1.25 comes from the frozen M640 development analysis; record its hash in the pre-collection freeze. The new games and seed block are independent of M640. Source-level algorithm reference: M640's frozen `m640_score_v2.py` and `m640_score_confirmation.py`; adapt only experiment identity, seed range, fixed gamma source, output paths, and bootstrap seed, then freeze the complete files before data collection. Do not copy Macondo or third-party code. Archive collector, scorer, freeze, manifest, panel, turn stream, log, integrity audit, analysis, and result report with hashes.

**Seed reservation:** 20271063-20271142 (80 games), entered in `docs/plan/benchmark-seeds.md` before collection. Next fresh Macondo seed after this reservation: 20271143.
