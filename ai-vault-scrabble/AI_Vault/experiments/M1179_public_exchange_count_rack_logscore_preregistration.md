# M1179 public exchange-count rack log-score development diagnostic

## Question

Can the publicly announced number of tiles exchanged improve prediction of the opponent's post-exchange rack over the uniform unseen-rack prior? This model marginalizes all exchanged face identities. Under the fixed policy assumption, an old rack is uniform over physical subsets, then the player selects uniformly among distinct legal exchange multisets; an exchange of size `k` is public, but its tile faces remain latent. Replacement tiles are drawn before returned tiles rejoin the bag.

## Evidence and limits

Use existing M1126 Quackle control/depth-2 traces, clusters 2–40. Cluster 1 is excluded because one actual rack label was exposed during schema validation. M1178 evaluated the same rack-label data using an invalid exact-face feature; this M1179 analysis is therefore **developmental and non-independent**, even though the candidate below uses only the public count. It cannot establish confirmation, live strength, or justify production integration. A genuinely independent dataset is required before those claims.

For each Quackle exchange, the immediately following Mitsake view supplies the public unseen pool, and the following Quackle decision's own rack is used only as an offline held-out label. Require the recorded turn sequence, bag/rack inventory, exchange legality, and positive baseline/posterior probabilities to match. No seeds or games are run or reserved.

## Frozen calculation

- Baseline probability of the observed rack: uniform physical 7-tile subset from the public unseen pool.
- Candidate probability: exact posterior conditioned only on exchange count. For a possible old rack, the count likelihood is the number of distinct exchange multisets of that size divided by the number of all distinct legal nonempty exchange multisets. Sum over hidden exchanged face identities and draw from the pre-exchange bag before returning tiles.
- Metric: per-event `log(P_count_posterior(actual rack) / P_uniform(actual rack))` in nats, pooled and by M1126 arm. Report all event scores and cluster-bootstrap 95% interval, 20,000 replicates, analysis RNG seed 11790001, resampling paired M1126 clusters 2–40.
- This is descriptive development evidence only; no outcome threshold, independent-confirmation claim, root-transfer gate, integration, seed reservation, or strength claim follows.

## Provenance

Input traces are local-only M1126 artifacts. The implementation must not condition on, store, or score the exact exchanged face multiset as an inference feature. The exchange-count public field is being added to `PublicView`; no exact-face field is exposed.
