# M1277: Macondo value-net root-transfer screen

**Route:** outcome-blind local development diagnostic. No official benchmark seeds, matches, M1253 outcomes, champion changes, or model training.

## Hypothesis

The pinned Macondo `macondo-tf` WDL value head will rank at least one production root choice better than Mitsake's current static equity ordering on independently held-out depth-two rack worlds, while scoring six roots within a 2,000 ms decision budget on the local Ryzen 7 PRO 8840HS.

## Frozen method

- Model: public `domino14/macondo-value-nets` revision `b8ccb8a`, `macondo-tf/1/model.onnx`, SHA-256 `14e9dc41f2f5a245409d8e222569747d5b9db0f7a1dd329b3dfd423aa56cee52`. Use local CPU ONNX Runtime with eight inference threads. Macondo Zig v1.0.8 `mlvec` supplies the exact 85-plane/72-scalar features; no Macondo source code or weights are copied into Mitsake.
- Positions: one playable, non-endgame public Mitsake turn per source cluster from M1126 clusters 1, 10, 11 (early; target bag 65), 20, 21, 30 (middle; target bag 32), and 31, 40 (late; target bag 13). Within each assigned cluster and phase, select the position minimizing absolute bag-count distance to target, then game index, then trace order. Clusters used by M1254 and M1273–M1275 are excluded. These eight clusters are disjoint from those prior screens. Cluster 2 is excluded because the feature smoke used it.
- For each position, rank legal roots with the production `equity` candidate pool and retain its first six. Score each candidate's post-move position with the model WDL head. The model selects the highest-WDL candidate; exact ties retain the lower production index. No candidate-pool expansion or tuning.
- Evaluate all six roots using 64 common opponent racks drawn from each public unseen pool. Use the existing native depth-two legacy transition diagnostic. The same worlds are used for the model and production choices. Do not use recorded game outcomes.
- For each position/world, use an identical deterministic native diagnostic seed across all six roots so any additional randomized transition work is paired as well as the sampled opponent rack. The model input represents the mover's public post-candidate state before refill; it receives no realized future draw or hidden opponent rack. Before scoring, assert the candidate-square and previous-opponent planes, post-move leave and unseen-count scalars, actor-oriented spread, and real-batch/single-row parity against known transitions.
- Primary estimand: paired held-out depth-two value, in points, for the model-selected root minus the production equity-selected root, averaged over positions. Uncertainty: 20,000 source-cluster bootstrap resamples, percentile 95% interval. Report root-change rate and phase results descriptively.
- Clock feasibility: measure Macondo feature extraction plus the six-row ONNX batch for each position. Gate requires every position to remain under 2,000 ms. Model/session startup is reported separately.

## Decision rule

Advance only as a promising development candidate if the mean primary delta is positive, its 95% cluster-bootstrap lower bound is above zero, and every position's feature-plus-inference time is under 2,000 ms. Otherwise close with no advance. Passing this diagnostic is not an external-strength result and does not authorize production integration or default changes. GPL-3.0 model licensing remains a separate integration constraint.

## Integrity and artifacts

Read only M1126 public decision traces needed to build the eight frozen positions. Do not read or use M1126 terminal results for scoring or selection. Preserve source-trace hashes, candidate identities, feature-input hashes, model hash, raw per-root reference values, timings, and independent aggregate reproduction. The model file stays in the existing local `.tools` bundle; NWL23 data remains local.
