# M1379 preregistration — independent terminal confirmation of frozen WDL transfer

## Question

Does the unchanged, frozen M1373 CPU WDL afterstate model transfer actual root choices into terminal match-point gains over the unchanged M1375 baseline chooser on independent fresh game clusters?

## Frozen policy and data

Use the exact M1375 runner, local model file and SHA-256 `5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31`. Preserve root-ply/style schedule, top-8 static support, candidate draw worlds, model architecture/features, inference aggregation, actor-public information, stochastic baseline selection, common continuation RNG, static continuation policy, move legality checks, and action/terminal scoring. Do not retrain, refit, tune, modify features, change candidate count, or inspect M1379 terminal outcomes before every root action has been locked. The M1379 runner is a copied orchestration wrapper only, with unique output paths, new seed blocks, durable per-root progress, and a new bootstrap RNG seed.

## Fresh seed blocks and stages

- Activation smoke: 137919998 (one root; excluded).
- Outcome-blind pilot: 137910000–137910023 (24 fresh roots; no terminal values).
- Confirmation, only if the unchanged pilot gate passes: 137920000–137921343 (1,344 fresh roots, one independent cluster/root).
- Root-cluster bootstrap RNG seed: 137930001.
- No M1373/M1374/M1375 seeds, M1378 public roots, official benchmark seeds, or prior game clusters are reused.

## Frozen gates and analysis

Pilot: 24/24 eligible roots, at least 2 action changes, legal actions, p95 root decision <=2,000 ms and max <=2,050 ms. Failure stops before any terminal values.

Confirmation: complete all 1,344 requested fresh roots, at least 80 eligible and >=5% action changes, no illegal actions/errors, p95 <=2,000 ms and max <=2,050 ms. The M1375 interval half-width was 0.0729 at N0=96; N=1,344 is 14x the independent cluster count, targeting approximately 0.020 half-width under the observed variance. Primary is paired candidate-minus-baseline match points, averaged by root; report a 20,000-resample root-cluster bootstrap 95% CI. Supporting outcome is terminal spread delta, plus mean/p50/p95/max decision latency and game-total chooser time. Advance only if mean MP delta >=+0.05/root and the 95% CI lower bound is >0, preserving the M1375 gate unchanged. Otherwise reject the frozen transfer as not independently confirmed. A pass permits only a separately registered serious-opponent comparison; it cannot promote a default.

No source-game outcome, hidden rack/order, or post-root information enters root selection or either policy. Hidden tiles are sampled only by the local simulator after locked actions. Store per-root progress with public seed/style, public root hash, action hashes, terminal score differences, and timing; do not serialize hidden tile assignments. Audit exact public-root hashes against reconstructed M1375 evaluation roots and all M1373 train/validation/heldout public board hashes, require zero overlap, and fail before terminal outcomes if any collision occurs. The 1,344-cluster estimate is based on the observed M1375 CI half-width and targets ~0.020 under unchanged variance; report realized interval width. Any incomplete run remains incomplete; never replace its seeds or reinterpret its gate.
