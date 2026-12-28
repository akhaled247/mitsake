# A132 independent scoring lanes: preregistration

**Tree node:** A132 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A132 outcomes.

## Mechanism (frozen)

Public lane-packing proxy: count of rows plus columns containing at least one
empty premium square, divided by 20. Fresh 300 static-equity games
`9540000001-9540000300`; post-reply states history>=2, bag>=8 record 13
public/own-rack features plus lane proxy and target next-own-turn lane proxy;
ridge alpha=10 no intercept; frozen control same target on 13 features without
lane proxy. Root action value averages over 12 coherent public worlds after
candidate/refill/max-score reply: `static_equity(action) + predicted_lane`;
select guard-feasible frozen top-six action; controls static-equity top and
native champion.

## Holdout screen

120 calibration games `9540100001-9540100120`: lane MAE candidate vs 13-
feature control; gate candidate lower MAE. 60 fresh roots
`9540200001-9540200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20, >=2 guard-feasible support actions), native seeds
`9540500001-9540500060`; selection 12 worlds/root `9540300001+root*12+w`,
evaluation 16 worlds/root `9540400001+root*16+w`. Gate: candidate mean
surviving scoring-lane proxy over next two actor static turns >= static
control; candidate eval spread > native/static control with paired CI lower>0
for candidate-minus-native; candidate eval MP > native. Report spread/MP,
lanes, switches, timing; if gates pass add default-off
`SearchAgent(a132_lane_packing=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9540000001-9540000300`; calib `9540100001-9540100120`; roots
`9540200001-9540200240`; selection `9540300001-9540300720`; eval
`9540400001-9540400960`; native `9540500001-9540500060`; bootstrap
`9540600001`.
