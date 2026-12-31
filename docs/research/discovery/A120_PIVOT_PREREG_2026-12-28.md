# A120 flexible stem pivots: preregistration

**Tree node:** A120 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A120 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9380000001-9380000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target sum of
actor's next two static-policy move scores; rows require three future turns;
ridge alpha=10 no intercept predicts next-two-turn points. Root action value
averages over 12 common coherent public worlds after candidate/refill/max-
score reply: `static_equity(action) + predicted_next2_points`; select
guard-feasible frozen top-six action. Control static-equity top; native
champion compared.

## Holdout screen

60 fresh roots `9380200001-9380200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9380500001-9380500060`; selection 12 worlds/root `9380300001+root*12+w`,
evaluation 16 worlds/root `9380400001+root*16+w` under static continuation.
Gate: candidate eval spread > native and static control with paired CI
lower>0 for candidate-minus-native; and candidate 25th-percentile per-root
next-two-turn actor points across roots >= static control. Report spread/MP,
lower-quartile points, switches, train MAE, timing; if gates pass add
default-off `SearchAgent(a120_stem_pivot=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9380000001-9380000300`; roots `9380200001-9380200240`; selection
`9380300001-9380300720`; eval `9380400001-9380400960`; native
`9380500001-9380500060`; bootstrap `9380600001`.
