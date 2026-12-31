# A127 runway to second setup: preregistration

**Tree node:** A127 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A127 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9470000001-9470000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target sum of
actor's next three static-policy move scores; rows require three future
turns; ridge alpha=10 no intercept. Root action value averages over 12
coherent public worlds after candidate/refill/max-score reply:
`static_equity(action) + predicted_setup_return`; select guard-feasible frozen
top-six action. Controls static-equity top and native champion.

## Holdout screen

60 fresh roots `9470200001-9470200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9470500001-9470500060`; selection 12 worlds/root `9470300001+root*12+w`,
evaluation 16 worlds/root `9470400001+root*16+w` under static continuation.
Gate: candidate mean realized setup return (next three actor static turn
scores) >= static control; candidate eval spread > native and static control
with paired CI lower>0 for candidate-minus-native. Report spread/MP, setup
return, switches, timing; if gates pass add default-off
`SearchAgent(a127_setup_runway=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9470000001-9470000300`; roots `9470200001-9470200240`; selection
`9470300001-9470300720`; eval `9470400001-9470400960`; native
`9470500001-9470500060`; bootstrap `9470600001`.
