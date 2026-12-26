# M1274 candidate-pool confirmation closeout

Date: 2026-12-21

## Result

The screen compared the existing native depth1 6x4 policy with the same policy
using `equity_score_union` on 12 fresh middle-game views from 12 source clusters
not used by M1254 or M1273. Each view had eight paired RNG streams, and every
planned root trial completed. The choice streams were evaluated on an
independent 32-world holdout from a 64-world common reference set.

Union minus equity held-out reference value was -0.113 points/view, with a
20,000-resample cluster bootstrap 95% interval [-0.340, 0.000]. The union
selected a move outside production equity six on 3/96 calls (3.125%). Mean
native call-time ratio was 1.437x. Most views selected the same move; one view
had a -1.361 point difference and the rest had zero mean difference.

## Decision

The preregistered positive-mean and positive-lower-interval gate failed. **NO
ADVANCE** for the broader candidate pool. Do not change a default or launch an
external panel from this screen. The M1273 two-view omission signal did not
replicate across fresh clusters; sampling instability remains a better target
for the next development question, while additional uniform root coverage has
weak support.

The reference evaluator is a proxy and the sample is small; this is not a
competitive strength claim. No match or official seed was used.

Evidence: `M1274_candidate_pool_confirmation.json`, preregistration, and
`mitsake/scripts/m1274_candidate_pool_confirmation.py`.
