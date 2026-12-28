# A141 bingo opportunity cost follow-up: preregistration

**Trigger:** census found 42/1000 full bingo opportunities (>=20 trigger) in
`9630200001-9630201000`; closed 792 no bingo, 160 no two feasible, 6 bag<20.

## Follow-up (frozen before labels)

Fresh 300 static-equity train games `9630000001-9630000300`; at own-turn
states history>=2, bag>=8 where a legal 7-tile bingo and ordinary play both
exist, record 13 public/own-rack features and target incremental value =
best `(score + leave_value(KLV))` bingo minus best ordinary play; ridge
alpha=10 no intercept vs margin+bag 3-feature control. 120 calibration games
`9630100001-9630100120`: held-out incremental-value MAE candidate vs control;
gate candidate lower MAE. If calibration passes, evaluate the 42 census
opportunities as roots (all fresh; no outcomes used yet) with selection worlds
12/root `9630300001+root*12+w` and evaluation worlds 16/root
`9630400001+root*16+w`; candidate value = `static_equity(action) +
predicted_bingo_incremental_value(post-reply state)`, guard-feasible top-six
selection vs static-equity and native champion (`9630500001-9630500042`).
Gate: candidate eval spread > native/static control with paired root-cluster
CI lower>0 for candidate-minus-native. Report spread/MP, incremental MAE,
switches, timing; if gates pass add default-off
`SearchAgent(a141_bingo_cost=True)` parity/clock tests; else close.

Bootstrap seed `9630600001`; no retuning/expansion/integration unless gates
pass; official seeds/promotion/default changes excluded.
