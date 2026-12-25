# M1392 preregistration — outcome-blind stratification for paired terminal MP

## Question

Can a cheap, outcome-blind two-ply margin proxy stratify physical worlds so that four expensive paired terminal evaluations estimate a fixed action pair's mean match-point difference more accurately than four uniformly sampled worlds, after charging the proxy's time?

This tests an estimator, not an engine candidate. It does not validate any previously failed policy. The target is the mean paired MP difference over the finite 16-world pool generated for each root under the frozen continuation policy.

## Fresh action pairs

Generate up to 40 fresh M1122-style local self-play trajectories with seeds **139200001–139200040**. At the first unfinished state with bag count 1–8, compare static equity rank one against the production SearchAgent (depth 1, six static candidates, four trials, the existing 2-second cap and other defaults). Lock one pair per seed only when the legal actions differ. Select the first 12 qualifying roots by SHA256 of `M1392|root|<seed>`. If fewer than 12 exist, stop before hidden-world sampling. Selection uses only public state and the two actions; do not inspect game outcomes.

## Fixed world pool and estimators

For each locked root, sample 16 independent without-replacement physical tile partitions/permutations from its public unseen multiset using world seeds 139210000–139210191. Apply both fixed actions to each same world. The reference value for that root is the full-pool mean paired terminal MP delta using the frozen native static-equity rank-one continuation, with normal Scrabble terminal settlement.

For every world, compute a cheap proxy after each fixed root action by taking exactly two further static rank-one plies (or settling early if terminal). Put the world in the `potential_crossing` stratum if proxy margins have different W/D/L signs or either absolute proxy margin is at most 20; otherwise put it in `same_result`. The rule and threshold are fixed before expensive terminal evaluation.

Compare repeated four-world estimates from (a) uniform sampling without replacement over all 16 and (b) stratified sampling without replacement. Stratified allocation is two per nonempty stratum when possible; if a stratum has fewer than two worlds, include all of it and allocate remaining slots to the other stratum; if one stratum is empty, sample four uniformly from the other. Weight stratum sample means by their full-pool proportions. Run eight deterministic independent sample selections per root; estimate finite-population standard errors with the finite-population correction.

## Primary metrics and gate

Primary is repeated-estimate RMSE against the full-pool reference, paired by root. Report RMSE ratio, root-cluster bootstrap 95% interval for stratified-minus-uniform mean squared error, sign agreement with the reference, interval coverage, stratum proportions, and proxy/reference evaluation CPU and wall cost. Bootstrap seed: `139230001`.

Advance the estimator only if stratified MSE is at least 20% lower than uniform, the paired root-cluster 95% interval's upper bound for stratified-minus-uniform MSE is below zero, and MSE per measured total second (proxy plus sampled expensive evaluations) improves by at least 10%. Otherwise close. The full-pool reference is exact only for the sampled finite pool; no population-wide or playing-strength claim follows.

## Integrity and privacy

Hash-lock the generator, root choices, source code, native implementation, and lexicon before worlds. Persist aggregate progress after each root. Never serialize public rack/board state, hidden rack, bag order, or full moves; retain only state/action hashes, root seed, world ID, stratum, paired terminal MP delta, and timing. No external-match seeds or NWL23 transfer. All estimator sampling streams are separate from SearchAgent RNG.
