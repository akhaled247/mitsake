# A138 board saturation frontier: preregistration

**Tree node:** A138 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A138 outcomes.

## Mechanism (frozen)

Frontier-loss feature: empty interior cells adjacent to occupied cells divided
by board tile count. Fresh 300 static-equity games `9600000001-9600000300`;
own-turn states history>=2, bag>=8 record 13 public/own-rack features plus
frontier-loss feature and target turns until next own legal maximum <=30
(censor4); rows require three future turns; ridge alpha=10 no intercept.
Root action value averages over 12 coherent public worlds after candidate/
refill/max-score reply: `static_equity(action) - 3.0 * predicted_saturation_turns`;
select guard-feasible frozen top-six action; controls static-equity top and
native champion.

## Holdout screen

120 calibration games `9600100001-9600100120`: saturation-timing MAE
candidate vs training-mean constant; gate lower MAE. 60 fresh roots
`9600200001-9600200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20, >=2 guard-feasible support actions), native seeds
`9600500001-9600500060`; selection 12 worlds/root `9600300001+root*12+w`,
evaluation 16 worlds/root `9600400001+root*16+w`. Gate: candidate eval spread
> native and static control with paired CI lower>0 for candidate-minus-native.
Report spread/MP, saturation MAE, switches, timing; if gates pass add
default-off `SearchAgent(a138_saturation=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9600000001-9600000300`; calib `9600100001-9600100120`; roots
`9600200001-9600200240`; selection `9600300001-9600300720`; eval
`9600400001-9600400960`; native `9600500001-9600500060`; bootstrap
`9600600001`.
