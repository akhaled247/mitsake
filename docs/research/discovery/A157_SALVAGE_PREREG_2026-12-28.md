# A157 premium salvage before exchange: preregistration

**Tree node:** A157 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A157 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity train games `9790000001-9790000300`; post-reply
states history>=2, bag>=8 record 13 public/own-rack features and target next
own static move score; ridge alpha=10 vs margin+bag 3-feature control.
120 calibration games `9790100001-9790100120`: next-score MAE candidate vs
control; gate lower MAE. 60 fresh roots `9790200001-9790200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions), native seeds `9790500001-9790500060`; candidate action value =
`static_equity(action) + predicted_next_score` over 12 coherent selection
worlds after candidate/refill/max-score reply; controls static-equity top and
native champion. Selection worlds `9790300001+root*12+w`; evaluation worlds
16/root `9790400001+root*16+w`. Gate: candidate mean two-turn net points
(next two actor static turn scores) >= static control; candidate eval spread
> native/static control with paired root-cluster CI lower>0 for candidate-
minus-native (bootstrap seed `9790600001`). Report spread/MP, two-turn points,
MAE, switches, timing; if gates pass add default-off
`SearchAgent(a157_salvage_exchange=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9790000001-9790000300`; calib `9790100001-9790100120`; roots
`9790200001-9790200240`; selection `9790300001-9790300720`; eval
`9790400001-9790400960`; native `9790500001-9790500060`; bootstrap
`9790600001`.
