# M1390 preregistration — Macondo action evidence for retained-rack posterior

## Question

Does the M1386 Macondo LEVEL5 action likelihood improve inference of the opponent's *retained post-play rack* after an observed ordinary play, beyond the physical conditional prior and the existing T=3 static-equity softmax? This is a posterior-quality and local-cost diagnostic only. It does not change production defaults or make a strength claim.

## Frozen cohort and privacy

Use replay-verifiable M1372 main-panel games only. Reconstruct games from public move notation and deterministic game seeds as in M1386. Reserve and exclude the M1386 hash-first smoke cluster and all 48 M1386 validation clusters. Hash-order remaining source seed clusters by `M1390|cluster|M1372|<seed>` and select the first 20. M1372 Macondo decision rows omit actor rack snapshots, so select one game per cluster by SHA256 of `M1390|game|<seed>|<game_index>` and replay that transcript to determine eligible actions. Within each cluster, select at most eight eligible actions ordered by SHA256 of `M1390|action|<seed>|<game_index>|<turn_index>`. Eligible actions are Macondo ordinary plays where the actor leaves at least two old-rack tiles after placement, draws at least one replacement tile, and the pre-action bag contains at least 10 tiles. Exclude exchanges, passes, bag-out transitions, and any view failing exact M1386 public-view replay integrity. Stop before scoring if fewer than 16 clusters or 80 actions qualify.

The actual post-play opponent rack is held transiently in replay memory solely as the posterior scoring target. Never pass it into any engine decision and never serialize rack, bag, move, board, or position records. Output aggregate metrics, seed-cluster counts, source hashes and replay integrity only. No game outcomes or future actions are read for cohort selection or scoring.

## Compared posteriors

For every action, use identical 128 conditional-hypergeometric old-rack proposals, proposal order, physical draw chronology and opponent-refill draws. The proposal conditions on the public played tiles and our subsequently observed refill, exactly as `update_draw_conditioned_rack_posterior`. On the same proposals compare:

1. `uniform`: unit action likelihood (physical conditional prior).
2. `T3`: current normalized score+KLV2 softmax action likelihood at temperature 3.
3. `LEVEL5`: fixed M1386 policy, probability mass 0.5/0.3/0.2 on exact static-equity ranks 1–3 (renormalized over available ranks), plus a 2% uniform legal-action floor. Illegal observed action receives only the uniform floor. No coefficients or model are fit on this cohort.

Compute action probabilities and physical transitions once per proposal stream, then derive all arms. Preserve proposal multiplicity and normalize importance weights. Record weighted effective sample size (ESS), unique retained-rack support, and inference CPU/wall cost. Use the estimator's weighted rack distribution before systematic resampling to avoid adding resampling noise.

## Outcomes and gates

Primary posterior-quality metric: mean per-action Brier score over all 27 tile-count marginals (with multiplicity-aware count targets) for the actual retained rack. Also report proper multiclass log score for actual rack multiset probability, mean absolute tile-count error, and exact-multiset hit probability. Compare paired per-cluster differences; bootstrap 20,000 clusters with fixed seed `1390001`.

Advance only to a separately preregistered fixed-forward-max-score decision-value screen if LEVEL5 improves Brier score over both uniform and T3 by at least 3% relative, its paired cluster-bootstrap 95% interval excludes zero in the improving direction, median ESS is at least 16, and p95 inference time is no more than 2x T3. A missing/unstable metric or fewer than the minimum cohort closes without inference. Predictive improvement alone does not authorize a production change.

## Integrity and artifacts

Protocol clarification before any rack scoring: the source does not log Macondo actor racks. To meet the CPU budget while keeping cluster sampling outcome-blind, one game is hash-selected within each of the first 20 hash-ordered disjoint clusters; eligibility is then determined by replaying those transcripts. No outcomes were opened and no posterior scores were computed before this clarification. Freeze source hashes and the deterministic cohort before posterior scores are computed. Reconstruct and compare every SearchAgent public snapshot to M1386's exact serializer, resolve every logged move uniquely, and require complete selected transcripts. Record actual run CPU time and process wall time. Keep all NWL23/KLV2 and private replay data local. Fresh bootstrap seed: `1390001`. No external-match seeds are used.
