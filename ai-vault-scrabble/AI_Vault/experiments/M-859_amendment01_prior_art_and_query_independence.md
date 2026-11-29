# M859 preregistration amendment 01: prior-art boundary and query independence

**Recorded before implementation, source freeze, or fixture execution.** This amendment clarifies the selected mechanism after repository-wide search found M412 and M691. It changes no finite-state fixture, expected value, comparator, gate, resource cap, or outcome criterion.

## Prior-art boundary

- **M412 paired knowledge-gradient** adaptively allocated a fixed number of noisy candidate evaluations over paired worlds using a flat-normal, one-step expected-terminal-maximum approximation. On its frozen M-411 roots, the treatment had +1.456 points of holdout regret versus paired sequential (95% CI [+0.279,+2.645]); reject that estimator/configuration and do not reuse those roots or outcomes.
- **M691 paired-scenario VOC** repeatedly estimated the *one-step* value of one additional scenario vector under a plug-in Gaussian posterior, with early stopping. Its development regret gate failed (+0.3822 vs uniform-128, CI [+0.3443,+0.4215]); heldout stayed sealed. Do not retune or reuse its synthetic laws/results.
- **M843** computes exact value for a single signal in a static finite decision problem; its run was pre-freeze exploratory. No M843 cases/data/code are reused.

M859 tests a different structural question: whether an exact *two-computation contingent policy* can outperform every fixed two-query schedule and a one-step greedy VOI policy when the first query determines which second query is informative. It uses a four-state deterministic utility table with fair query noise, a fixed two-call budget, exhaustive policy enumeration, and no stopping, Gaussian approximation, estimated rewards, rollout data, or fit parameters. This is a theory/correctness stepping stone motivated by M412/M691's myopic-model failures, not an attempted replication or repair of their estimator. A pass cannot authorize Scrabble integration or strength inference.

## Query randomness

Conditional on the hidden state, each query's random outcome coin is independent of every other query outcome and of all prior query randomness. `X` is deterministic. `Y0` and `Y1` reveal the designated bit in their active branch; in their inactive branch each returns a fresh independent fair bit. The query is not repeated, so each policy consumes at most two distinct query actions.

## Reproduction linkage

Include this amendment in the M859 source freeze. The M859 fixture still consists only of the four uniform hidden states and the likelihood rows in the main preregistration; no M412, M691, or M843 records enter the calculation.
