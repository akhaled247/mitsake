# A136 premium chaining: preregistration

**Tree node:** A136 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A136 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9580000001-9580000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target sum of actor
next two static-policy move scores whose placements cover any premium square;
ridge alpha=10 no intercept. Root action value averages over 12 coherent
public worlds after candidate/refill/max-score reply:
`static_equity(action) + predicted_chained_points`; select guard-feasible
frozen top-six action; controls static-equity top and native champion.

## Holdout screen

120 calibration games `9580100001-9580100120`: chained-points MAE candidate
vs control; gate lower MAE. 60 fresh roots `9580200001-9580200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions), native seeds `9580500001-9580500060`; selection 12 worlds/root
`9580300001+root*12+w`, evaluation 16 worlds/root `9580400001+root*16+w`.
Gate: candidate mean chained points >= static control; candidate eval spread
> native/static control with paired CI lower>0 for candidate-minus-native.
Report spread/MP, chained points, MAE, switches, timing; if gates pass add
default-off `SearchAgent(a136_premium_chain=True)` parity/clock tests; else
close.

Seed bands exact-boundary checked before prereg: train
`9580000001-9580000300`; calib `9580100001-9580100120`; roots
`9580200001-9580200240`; selection `9580300001-9580300720`; eval
`9580400001-9580400960`; native `9580500001-9580500060`; bootstrap
`9580600001`.
