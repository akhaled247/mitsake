# M1274 candidate-pool development confirmation

Date: 2026-12-21

## Question

Does the existing `equity_score_union` root pool recover value on fresh
middle-game views where the 6-root `equity` pool may omit a strong play? M1273
found two such views with positive split-holdout reference deltas, while M1254
found negative average value from the broader pool. This route tests that
conflict on cluster-disjoint views before any external comparison.

No M1253 results/outcomes, official seeds, game matches, or default changes are
in scope. The test is a development screen only.

## Frozen sample and arms

- Use 12 unique M1126 control clusters not represented in any M1254 selected
  view or M1273 selected view. Select one eligible middle-game public play view
  per cluster (bag 20-44), nearest bag count to 32, with deterministic
  cluster/game/bag tie-breaks. Select clusters at evenly spaced quantiles of
  the eligible sorted cluster list.
- On each view, compare Rust native SearchAgent depth1, six requested roots,
  four trials, guard enabled, `candidate_pool=equity` versus
  `candidate_pool=equity_score_union`; use eight paired RNG seeds.
- Confirm both arms' actual root sets and completed work from reconstructed
  candidate pools and `SearchStats`; require all planned root trials to finish.
- Evaluate every union root on 64 common legacy depth2 worlds independent of
  choice streams. Split 32 discovery / 32 holdout. The primary development
  metric is the per-view mean holdout value of union-policy selected moves minus
  equity-policy selected moves, averaged over the eight paired streams.
- Report paired cluster-bootstrap 95% interval, selected-root omission rate,
  actual roots/trials, and native call time. No outcome-based or external claim.

## Decision rule

GO_FURTHER to a separately preregistered fair-clock external panel only if the
mean paired holdout value difference is positive and the cluster-bootstrap
95% interval lower endpoint is above zero. Otherwise NO_ADVANCE. This screen
does not authorize a default change even if it passes. Criteria are fixed
before execution; the depth2 reference remains an imperfect proxy for wins.
