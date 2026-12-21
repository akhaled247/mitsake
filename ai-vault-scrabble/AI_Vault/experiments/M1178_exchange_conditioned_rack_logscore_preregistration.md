# M1178 exchange-conditioned opponent-rack log-score diagnostic

## Question and hypothesis

Does observing a legal public Quackle exchange improve prediction of the opponent's post-redraw rack beyond the ordinary uniform unseen-rack prior? The fixed model assumes the old rack is a uniform physical subset of public unseen tiles and, conditional on that rack, the opponent chooses uniformly among distinct legal exchange multisets. It draws replacement tiles from the pre-exchange bag and returns exchanged tiles afterward, matching live `Game._exchange`.

Primary hypothesis: this exchange-conditioned posterior has lower exact-rack log loss than the uniform unseen-rack prior on observed Quackle exchange positions. This is a calibration diagnostic only. It does not establish that Quackle follows the assumed exchange policy, that a posterior changes a root decision beneficially, or that engine strength improves.

## Frozen data and eligibility

- Source: all durable M1126 Quackle Toronto decision traces, control and depth-2 arms, 40 paired seed clusters, local NWL23 host data only. No games or match seeds are run or reserved.
- Primary evaluation excludes cluster 1 in both arms. During outcome-blind schema validation, one actual Quackle rack label from that cluster was displayed; no score was computed. Clusters 2–40 are the confirmatory analysis set. Cluster 1 may be reported only as excluded provenance, never pooled into the primary result.
- Eligible event: a completed Quackle exchange with pre-exchange bag count at least 7, a following Mitsake decision, and a subsequent Quackle decision whose private own rack is the post-exchange rack label. The unseen multiset at Mitsake's immediately following decision is the public pool of the Quackle rack plus bag; exchange and redraw only move tiles within this pool. The subsequent Quackle rack is unchanged through Mitsake's intervening turn.
- Any missing ordering, rack-size mismatch, tile conservation failure, illegal exchange, or zero posterior probability is an integrity failure. Do not silently substitute another rack label or prior.

## Frozen models and metric

- Baseline: uniform physical 7-tile rack from the post-exchange public unseen multiset. For actual rack multiset `R` and pool counts `U`, its probability is `prod_face C(U_face, R_face) / C(sum(U), 7)`.
- Candidate: exact posterior conditioned on the observed exchange under the M835 uniform-distinct-legal-action model and draw-before-return transition. Compute the probability of the one observed post-exchange rack by summing over its possible retained old-rack submultisets; compute the exchange evidence normalizer by dynamic programming. No rack likelihood parameter is fitted.
- Per-event gain in nats is `log(P_candidate(actual rack) / P_baseline(actual rack))`. Positive means the candidate assigns more probability to the held-out rack. Report mean per eligible exchange, arm-specific means, counts and complete-game-cluster uncertainty.
- Primary interval: 20,000 paired cluster bootstrap replicates, sampling eligible clusters 2–40 with replacement and aggregating sums and event counts. Fixed analysis RNG seed 11780001. Arms are retained as paired observations within each resampled cluster.

## Decision rule

Advance only to a separately preregistered root-transfer diagnostic if the pooled mean gain is at least **+0.10 nats/exchange**, its cluster-bootstrap 95% lower bound is **above 0**, and both M1126 arms have positive descriptive mean gain. Otherwise close with no advance. No tuning, cohort changes, or post-result criterion changes. Even a pass does not authorize production integration, official seeds, a strength claim, or champion change.

## Integrity and provenance

The diagnostic reads only existing local traces and writes one new result file with source paths, event identifiers, probabilities, and cluster aggregates. It does not inspect game outcomes for selection and does not modify historical M1126 artifacts. The independently tested exact target-rack probability helper is in `mitsake/scrabble_engine/m835_exchange_belief.py`; focused correctness tests compare it against the exhaustive posterior on miniature pools.
