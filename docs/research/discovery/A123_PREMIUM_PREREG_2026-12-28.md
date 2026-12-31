# A123 premium exhaustion tempo: preregistration

**Tree node:** A123 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A123 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9410000001-9410000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target future count
of premium squares covered by actor's subsequent static-policy plays; ridge
alpha=10 no intercept. Root action value averages over 12 common coherent
public worlds after candidate/refill/max-score reply:
`static_equity(action) + predicted_future_premium_captures`; select guard-
feasible frozen top-six action. Controls static-equity top and native champion.

## Holdout screen

120 fresh static-equity calibration games `9410100001-9410100120` (prediction
MAE candidate vs margin+bag feature control; diagnostic). 60 fresh roots
`9410200001-9410200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20, >=2 guard-feasible support actions), native seeds
`9410500001-9410500060`; selection worlds 12/root `9410300001+root*12+w`,
evaluation worlds 16/root `9410400001+root*16+w` under static continuation.
Gate: candidate mean future premium captures over next two actor static plays
>= static control; candidate eval MP > native champion with paired root-cluster
CI lower>0 for candidate-minus-native MP. Report spread/MP, premium captures,
switches, timing; if gates pass add default-off
`SearchAgent(a123_premium_tempo=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9410000001-9410000300`; calib `9410100001-9410100120`; roots
`9410200001-9410200240`; selection `9410300001-9410300720`; eval
`9410400001-9410400960`; native `9410500001-9410500060`; bootstrap
`9410600001`.
