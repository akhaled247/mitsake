# M1385 preregistration — predict serious-opponent reply choices

## Question

Does a simple alternative to Mitsake's max-score reply model better predict actual Macondo Zig v1.0.8 `go auto` actions on unseen game clusters? This tests whether the reply-selection component is mismatched to the benchmark opponent before spending on terminal or strength panels.

## Data and models

Train model choice only on the M1350 control arm's completed Macondo decision records; validate on disjoint M1372 Macondo decision records. Selection reads public view and routing identifiers only. The acting Macondo rack is public to that actor; use only its public view and selected move label. Do not inspect game outcome, spread, final scores, hidden rack fingerprints, or future turns. Deterministically select up to 16 Macondo play decisions per source seed cluster by SHA256 of dataset/seed/turn; use all M1350 clusters for training and 48 M1372 clusters for validation, selected by SHA256 cluster order. Exclude non-play choices.

For each recorded public state, compute legal-move count, the highest-score legal moves, and top-three native static-equity moves. Compare three fixed reply-choice models: max-score (uniform over exact score ties), max-equity (uniform over top static-equity ties), and LEVEL5-style top-three mixture (0.5/0.3/0.2). Add a fixed 2% uniform-legal-move noise floor to each probability model. Use cluster-mean negative log likelihood, not game outcomes. Select the lower-training-loss alternative between max-equity and LEVEL5 mix; validation is opened only after that choice is locked.

## Gate

On the 48 held-out M1372 clusters, advance only if selected candidate reduces cluster-mean log loss vs max-score by at least 0.02 nats/action and its 20,000-resample cluster-bootstrap 95% lower bound is above zero. Report top-1 accuracy, top-three coverage, entropy/log loss, action count, phase strata, and runtime as diagnostics. A pass permits a separately registered public-root decision-value/terminal test; it does not establish playing strength or authorize a default change. No official seeds, terminal worlds, or external matches.

Fresh bootstrap seed 138550001. Source/code/assets frozen before scoring. No per-result retuning.
