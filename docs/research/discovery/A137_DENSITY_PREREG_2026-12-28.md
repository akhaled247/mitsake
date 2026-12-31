# A137 parallel scoring density: preregistration

**Tree node:** A137 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A137 outcomes.

## Mechanism (frozen)

Parallel scoring-density proxy: count empty interior squares with both a
horizontally occupied neighbor and a vertically occupied neighbor, scaled
/10. Fresh 300 static-equity games `9590000001-9590000300`; post-reply states
history>=2, bag>=8 record 13 public/own-rack features plus density proxy and
target next-own static move score; ridge alpha=10 no intercept; control same
target on 13 features without proxy. Root action value averages over 12
coherent public worlds after candidate/refill/max-score reply:
`static_equity(action) + predicted_next_score`; select guard-feasible frozen
top-six action; controls static-equity top and native champion.

## Holdout screen

120 calibration games `9590100001-9590100120`: density-score MAE candidate vs
control; gate lower MAE. 60 fresh roots `9590200001-9590200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions), native seeds `9590500001-9590500060`; selection 12 worlds/root
`9590300001+root*12+w`, evaluation 16 worlds/root `9590400001+root*16+w`.
Gate: candidate mean next-two-turn points (cross points proxy) >= static
control; candidate eval spread > native/static control with paired CI lower>0
for candidate-minus-native; candidate eval MP > native. Report spread/MP,
points, MAE, switches, timing; if gates pass add default-off
`SearchAgent(a137_density=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9590000001-9590000300`; calib `9590100001-9590100120`; roots
`9590200001-9590200240`; selection `9590300001-9590300720`; eval
`9590400001-9590400960`; native `9590500001-9590500060`; bootstrap
`9590600001`.
