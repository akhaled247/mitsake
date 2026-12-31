# A150 partial stem salvage: preregistration

**Tree node:** A150 (parent E04), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A150 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity train games `9720000001-9720000300`; post-reply
states history>=2, bag>=8 record 13 public/own-rack features and target next
own static move score; ridge alpha=10 vs margin+bag 3-feature control.
120 calibration games `9720100001-9720100120`: next-score MAE candidate vs
control; gate lower MAE. 60 fresh roots `9720200001-9720200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions), native seeds `9720500001-9720500060`; candidate action value =
`static_equity(action) + predicted_next_score` over 12 coherent selection
worlds after candidate/refill/max-score reply; controls static-equity top and
native champion. Selection worlds `9720300001+root*12+w`; evaluation worlds
16/root `9720400001+root*16+w`. Gate: candidate mean miss-conditional
salvage score (next two actor static turn scores) >= static control;
candidate eval spread > native/static control with paired root-cluster CI
lower>0 for candidate-minus-native (bootstrap seed `9720600001`). Report
spread/MP, salvage score, MAE, switches, timing; if gates pass add default-off
`SearchAgent(a150_stem_salvage=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9720000001-9720000300`; calib `9720100001-9720100120`; roots
`9720200001-9720200240`; selection `9720300001-9720300720`; eval
`9720400001-9720400960`; native `9720500001-9720500060`; bootstrap
`9720600001`.
