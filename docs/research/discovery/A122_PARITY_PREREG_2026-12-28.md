# A122 turn-parity swing: preregistration

**Tree node:** A122 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A122 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9400000001-9400000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target future scoring-
turn differential over remaining game (`count future actor positive-score
turns - count future opponent positive-score turns`); ridge alpha=10 no
intercept candidate; frozen control same ridge on 3 margin+bag features.
Root action value averages over 12 common coherent public worlds after
candidate/refill/max-score reply: `static_equity(action) + predicted_turn_diff`;
select guard-feasible frozen top-six action; controls static-equity top and
native champion.

## Holdout screen

120 fresh static-equity calibration games `9400100001-9400100120` (future
turn-diff MAE candidate vs margin+bag control; paired game bootstrap CI
`9400600001`). Gate: candidate turn-diff MAE lower than control. Then 60 fresh
roots `9400200001-9400200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9400500001-9400500060`; selection 12 worlds/root `9400300001+root*12+w`,
evaluation 16 worlds/root `9400400001+root*16+w`. Gate: candidate eval spread
> native and static control in mean with paired CI lower>0 for candidate-
minus-native. Report spread/MP, MAE, switches, timing; if gates pass add
default-off `SearchAgent(a122_turn_parity=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9400000001-9400000300`; calib `9400100001-9400100120`; roots
`9400200001-9400200240`; selection `9400300001-9400300720`; eval
`9400400001-9400400960`; native `9400500001-9400500060`; bootstrap
`9400600001`.
