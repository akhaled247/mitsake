# M1235 full-action MAGPIE policy prediction

**Registered held-out prediction gate passed; no engine source/default change.** Conditional logistic choice over each exact legal play set, using score, remaining-rack KLV2 leave, tiles played, and bingo status, was compared with the same model using score alone. Five-fold validation held out eight whole source-seed clusters per fold and covered **604** MAGPIE plays from **40** clusters. Candidate-minus-baseline NLL reduction was **+0.42812 nats/action**, with cluster-bootstrap 95% CI **[+0.28556,+0.59238]**, clearing the preregistered positive-mean and positive-lower-bound gates. Top-1 accuracy rose from **19.70%** to **20.70%**. The NLL gain was +0.46810 early (367 plays) and +0.36621 middle (237 plays).

Integrity: all 604 logged plays matched one exact generated legal action; held-out row hashes were unique; the five folds each held out eight clusters; all fold models converged. Independent replay from saved numeric predictions reproduced the mean, top-1 rates, and 20,000-replicate cluster-bootstrap interval exactly. No rack or board/action identity was persisted.

The exact Python legal-set extraction took **5,068.318 seconds** (84.5 minutes). This is a one-time research cost and makes Python full-trace replay an inefficient route for further policy work. Any follow-up must use the native exact move generator or cached compact action features, verify parity before worlds, and report end-to-end cost. The prediction pass does not establish sampled-rack calibration, root-transfer benefit, or playing strength; it only supports a separate registered root-transfer screen using fold-excluded models.

The initial invocation failed before fitting because board reconstruction omitted `sync_placed_count()`; the stop is recorded in `M1235_first_run_integrity_stop.log`. The corrected deterministic run preserved cohort, features, fold assignment, solver, and gate.

Artifacts: preregistration, runner, results JSON, and first-run stop log. M1089 trace SHA-256 is recorded in the results JSON.
