# A182 leave length neutrality: preregistration

**Tree node:** A182 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A182 outcomes.

## Mechanism (frozen)

Cross-length static-value bias correction on 300 fresh static-equity training
games `1100000001-1100000300`. At eligible actor turns (history>=2, bag>=8,
chosen move is a play), record move length, static equity value
`score + leave`, and target = actor's next own static move score. Estimate
length-specific bias `bias[L] = mean(target - static_equity)` over training
states by play length L=1..7. Candidate action value =
`static_equity(action) + bias[length(action)]`; frozen control action value =
`static_equity(action)` (zero bias). On calibration 120 games
`1100100001-1100100120` in the same state filter, compute per-length mean
residual of projected value vs next own static score for lengths with at least
5 states; length-stratified bias = mean absolute per-length mean residual.
Gate candidate length-stratified bias lower than control.

Root selection on 60 fresh roots `1100200001-1100200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions compared by candidate length-corrected static
value; controls static-equity top and native champion seeds
`1100500001-1100500060`; evaluation worlds 16/root
`1100400001+root*16+w` under static continuation. Gate: candidate length-
stratified bias lower than control; candidate eval spread > native champion
with paired root-cluster bootstrap 95% CI lower>0 (seed `1100600001`). Report
length bias, spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a182_length_neutral=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1100000001-1100000300`; calib `1100100001-1100100120`; roots
`1100200001-1100200240`; eval `1100400001-1100400960`; native
`1100500001-1100500060`; bootstrap `1100600001`.
