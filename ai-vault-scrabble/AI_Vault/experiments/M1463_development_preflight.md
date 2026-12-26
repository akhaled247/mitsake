# M1463 outcome-blind development preflight

On 60 fresh local Greedy-prefix public states, explicit M1462 canonical unseen
ordering changed the champion action vs control on **12/60** games, produced
exact live-vs-sorted invariance on **60/60** games, and had candidate decision
mean/p95/max 71.7/145.0/332.5 ms with zero calls above 2,000 ms. Control mean
98.6 ms, max 858.5 ms. No outcome or hidden-state field was read.

Focused test: `pytest tests/test_m1462_canonical_unseen.py -q` -> 1 passed
(raw order dependence on fixture, canonical patch equality, idempotent restore).
Evidence: `M1463_development_preflight.json`;
`mitsake/scripts/m1463_canonical_unseen_preflight.py`.
