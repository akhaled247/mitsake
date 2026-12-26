# M1410 preregistration — terminal match-point stratification

## Question and hypothesis

Can an inexpensive two-ply max-score proxy identify common worlds where two locked root actions have the same W/D/L result, allowing a fixed budget of full static terminal continuations to estimate paired match-point difference more accurately? The estimator must include the cost of scoring the full proxy pool. This is an experiment-design diagnostic, not an engine strength claim.

## Fresh cohort and frozen actions

Use 24 fresh deterministic local self-play roots, seeds 14101001–14101024, from M1399's existing public-root collector. Require at least four roots where current 6x4 depth-one and static score-rank-one choose different legal actions; otherwise stop before world generation. Freeze every root/action before hidden-world sampling. For each changed root, generate 16 independent physical assignments from the public unseen multiset using a SHA-256 namespace `M1410:<root-seed>:<world-index>`. Keep each assignment shared between both root-action branches. No outcomes inform root or action selection.

## Estimators

For each world, run the same cheap two-reply max-score proxy after each locked action. Label the world `cross` when the proxy W/D/L categories differ and `same` otherwise. Then run both actions to terminal with the existing max-score policy on all 16 worlds, using identical world assignment and RNG namespace per pair. Terminal outcomes are the finite-pool reference.

Compare 2,000 deterministic repeated estimates at six expensive worlds per root: uniform sampling without replacement, and proxy-stratified sampling without replacement. Stratified estimates weight each stratum mean by its full 16-world pool proportion; allocate six samples proportional to stratum size, forcing at least one from each nonempty stratum. If a stratum is empty, use uniform sampling. Keep the production RNG independent. Persist aggregate W/D/L deltas, proxy strata counts, run costs and hashes; do not persist hidden racks, bags, board states, or action traces.

## Advance gate

Require at least four changed roots and at least three roots with nonzero finite-pool terminal MP delta. Advance only if the across-root stratified RMSE is at least 25% below uniform RMSE, a root-cluster bootstrap 95% interval for `RMSE_uniform - RMSE_stratified` is strictly positive, and proxy CPU time is no more than 25% of the six-world terminal-evaluation CPU time. This gate advances only to a separate serious-opponent estimator screen. No production/default change follows.

## Integrity and limits

Verify both root actions are legal, all terminal replays finish, and paired branches use the same public-root worlds. Seeds are disjoint from M1399 and M1409. Freeze code and dependencies before smoke/main. No external or official match seeds. Unresolved integrity failures stop the experiment without outcome analysis.
