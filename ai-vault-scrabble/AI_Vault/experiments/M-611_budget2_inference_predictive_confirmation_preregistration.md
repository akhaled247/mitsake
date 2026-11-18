# M611 preregistration: fresh budget-2 inference predictive confirmation

**Date:** 2026-11-14. **Class:** held-out rack prediction confirmation, not playing-strength evidence.

## Hypothesis

Under the pinned context-bound Macondo v0.13.9 helper, budget-2 rack inference will assign higher probability to the opponent's true post-play leave than its prior on fresh NWL23 trajectories. The test repeats each frozen inference three times to estimate the helper's fixed-setting predictive score and to separate inference reproducibility from deadline-sensitive BestPlay move/details.

## Fresh collection

- Reserve 20 fresh seeds `20270453-20270472`; no replacement, pooling, or reuse of M608 labels.
- Repeat the corrected M608 collection exactly: EX-182 union SearchAgent, Macondo v0.13.9 `SIMMING_BOT`, NWL23, 12 candidates, 8 trials, depth 2, 1200ms rollout cap, one thread, full frozen helper environment, search-seat acting-rack telemetry used only for post-play truth reconstruction.
- Select the earliest public-history-eligible Macondo-to-move play state per game with the same M608 rule. Require at least 15 unique eligible game groups; no label- or inference-dependent filtering.
- Collection cap 1800s; inference/prediction plus scoring cap 900s.

## Inference and scoring protocol

- Use the isolated v0.13.9 context-bound helper, `SIMMING_INFER_BOT`, inference budget 2, 200 mini-sim iterations, tau 0.05, one thread, fixed helper seed `2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be`, 3s decision context, and 8s per-call process cap.
- Phase A: make three calls per selected state with no true-leave label. Freeze all outputs, source/data hashes, and call order before loading target labels. All 3 calls per state remain in the dataset.
- Phase B: make three calls with the already-frozen true leave supplied only to the helper's post-search diagnostic scorer. Pair by fixture and repeat index. Do not require BestPlay move or search-details identity: those outputs are deadline-sensitive and are not the predictive estimand.
- Integrity gates: every call returns successfully; all histories pass exact GCG/CGP parity; each fixture has matching normalized inference diagnostics across all six calls (exclude elapsed nanoseconds only); labelled and unlabelled paired inference diagnostics match; all three labelled true-leave scores match within each fixture. No partial-group dropping or replacements.
- Compute gate: at least 80% of eligible game groups have all six calls completing both mini-simulations and median inference time <2.25s. The 3s decision context remains fixed.

## Metrics and decision rule

For each game, average the three labelled `LiftBits = log2(posterior true-leave probability) - log2(prior true-leave probability)` values. Primary metric is the equal-game-weighted mean and 20,000-replicate game-cluster bootstrap 95% interval (seed 611). Support requires the lower endpoint >0. At least 15 eligible groups, all integrity gates, and compute gate must pass. If any gate fails, classify as invalid/infeasible with no predictive claim. No repeated looks, filtering, reweighting, or threshold changes.

## Interpretation and falsification

A passing result supports only hidden-rack predictive utility of this bounded inference setting on the registered opponent mixture. It does not establish improved move choice or strength. A nonpositive lower endpoint falsifies the registered predictive hypothesis at this setting. An integrity failure means the test is invalid, not that the algorithm is better or worse. No default/champion/promotion change. Any competitive evaluation requires a separate fresh multi-opponent, compute-matched panel under the existing EX-182 promotion court.

## Method source and prior evidence

M565 supports the fixed `softmax(static_equity/4)` opponent action model; M604 already uses that likelihood in rack inference. M605/M607 did not establish support or feasibility. M608 is invalid under its original exact full-telemetry parity gate and its opened labels are retired. M609/M610 support inference-score repeatability on four development fixtures but exposed runner-summary bugs; corrected audits, not original move counts, are authoritative. M611 therefore freezes an inference-specific estimand and explicitly separates move-search telemetry.

