# M1279: teacher-root transfer to paired terminal outcomes

Outcome-blind local development diagnostic; no official match seeds, M1253 outcomes, model training, champion change, or production integration.

## Motivation and fixed choices

M1277 used a points-based depth-two reference for a model whose head predicts mover-perspective WDL. Its negative result may reflect target mismatch. This diagnostic tests that possibility with actual terminal W/D/L outcomes under fixed public continuation policies.

Reuse only M1277's eight already frozen M1126 public views, six-root production equity pools, and frozen model/equity root indices. Do not use M1277 reference values to select or alter the roots. Each source cluster gets 32 fresh hidden-world assignments from seed namespace 127909041. For every world, play both root actions under both continuation policies: existing deterministic max-score play and the existing Mitsake depth1 SearchAgent continuation (6 roots × 12 trials, 200 ms decision cap). The same hidden rack, bag order, continuation policy, and deterministic search seed are paired across the two root actions. Full legal games continue to terminal. Run and verify one separate preflight world before the registered 32-world set; exclude it from all analyses.

## Estimand and gates

Primary: model-root minus equity-root match points (win=1, draw=0.5, loss=0) under the depth1-search continuation, averaged equally across the eight independent source clusters. Secondary: the same contrast under max-score continuation, spread, root-choice change rate, terminal completion, legal actions, and actual game-total thinking time. Add M1277's measured per-view model feature-plus-inference time to the model arm's root decision clock; report it separately from continuation time. Candidate generation/root-pool work is shared by both arms and not charged in this fixed-root assay.

Use 20,000 hierarchical bootstrap draws: resample eight source clusters, then 32 paired worlds within each sampled cluster. Evidence for useful WDL transfer requires positive primary mean and a strictly positive 95% interval lower bound, with all games terminal and legal. This is a development advance signal only, not an external strength or default-promotion gate. If it fails, reject model root ranking despite any depth-two point-value result.

## Integrity

Do not read M1126 terminal outcomes or M1253 outcomes. Record public trace hashes, frozen root identities, all fresh world assignments, raw terminal outcomes/action traces, clocks, runner hash, and failure status. Partial runs receive no aggregate inference. The first separate preflight assignment (`127909041 XOR 0x7F000000`) failed its terminal/deterministic replay gate and is retired; retry preflight passed on disjoint assignment `127909041 XOR 0x7F000001`, under max-score deterministic replay. Full-run namespace `127909041` stopped after one game on a runner metadata-key error; its partial record is preserved. Namespace `127909042` completed 1,024 games but the independent auditor found one reused hidden-world assignment from the partial run (all four cells for that world); the entire run and all aggregate outcomes are invalid and excluded from inference. Fresh full-run namespace `127909073` uses disjoint bit-partitioned seed fields for namespace/cluster/bag/world. All cohort, estimator, outcome, and adoption criteria remain unchanged.
