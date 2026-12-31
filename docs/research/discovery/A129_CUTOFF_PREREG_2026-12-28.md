# A129 exchange cutoff anticipation: preregistration

**Tree node:** A129 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A129 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9500000001-9500000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target turns until a
future own turn after exchange cutoff (`bag<7`) with legal max score `<20`
within three turns (censor4); ridge alpha=10 no intercept. Root action value
averages over 12 coherent public worlds after candidate/refill/max-score
reply: `static_equity(action) - 3.0 * predicted_trapped_turns`; select
guard-feasible frozen top-six action. Control static-equity top; native
champion compared.

## Holdout screen

60 fresh roots `9500200001-9500200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9500500001-9500500060`; selection 12 worlds/root `9500300001+root*12+w`,
evaluation 16 worlds/root `9500400001+root*16+w` under static continuation.
Gate: candidate eval spread > native and static control with paired CI
lower>0 for candidate-minus-native; candidate mean trapped poor-rack actor
turns after cutoff over next three static plays <= static control; candidate
eval MP > native. Report spread/MP, trapped counts, switches, train MAE,
timing; if gates pass add default-off
`SearchAgent(a129_cutoff_timing=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9500000001-9500000300`; roots `9500200001-9500200240`; selection
`9500300001-9500300720`; eval `9500400001-9500400960`; native
`9500500001-9500500060`; bootstrap `9500600001`.
