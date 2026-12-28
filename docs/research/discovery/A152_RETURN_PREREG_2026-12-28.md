# A152 return contamination: preregistration

**Tree node:** A152 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A152 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9740000001-9740000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target opponent's
next two static-policy move scores (opposing draw-value proxy); ridge alpha=10
vs margin+bag 3-feature control. 120 calibration games
`9740100001-9740100120`: opposing draw-value MAE candidate vs control; gate
lower MAE. 60 fresh roots `9740200001-9740200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions),
native seeds `9740500001-9740500060`; candidate action value =
`static_equity(action) - predicted_rival_next2` over 12 coherent selection
worlds after candidate/refill/max-score reply; controls static-equity top and
native champion; selection worlds `9740300001+root*12+w`, evaluation worlds
`9740400001+root*16+w`. Gate: candidate eval spread > native/static control
with paired root-cluster CI lower>0 for candidate-minus-native; candidate
mean rival next-two-turn value >=? report; seed `9740600001`. Report spread/
MP, rival value, MAE, switches, timing; if gates pass add default-off
`SearchAgent(a152_return_contamination=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9740000001-9740000300`; calib `9740100001-9740100120`; roots
`9740200001-9740200240`; selection `9740300001-9740300720`; eval
`9740400001-9740400960`; native `9740500001-9740500060`; bootstrap
`9740600001`.
