# A181 marginal replacement price: preregistration

**Tree node:** A181 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A181 outcomes.

## Mechanism (frozen)

Marginal tile-price model on 300 fresh static-equity training games
`1080000001-1080000300`. At post-reply actor states (history>=2, bag>=8),
record rack composition features: constant 1 plus counts of each of the 26
letters and blank, scaled by 1/7. Target: actor's next static move score.
Ridge alpha=10 estimates per-tile marginal replacement prices (tile counts to
next-turn scoring); frozen control is ridge alpha=10 on the three baseline
public features (margin/50, sqrt(unseen)/10, product) predicting the same
target. Calibration on 120 fresh games `1080100001-1080100120` in the same
state filter: next-turn score MAE candidate vs control; gate candidate MAE
lower.

Root selection on 60 fresh roots `1080200001-1080200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions evaluated by `static_equity(action) + predicted
next-turn score` from the candidate tile-price model after candidate, refill
and opponent max-score reply over 12 coherent selection worlds
(`1080300001+root*12+w`). Controls static-equity top and native champion seeds
`1080500001-1080500060`; evaluation worlds 16/root `1080400001+root*16+w`
under static continuation. Gate: candidate calibration MAE lower than control;
candidate eval spread > native champion with paired root-cluster bootstrap 95%
CI lower>0 (seed `1080600001`). Report MAE, two-turn net points, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a181_tile_price=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1080000001-1080000300`; calib `1080100001-1080100120`; roots
`1080200001-1080200240`; selection `1080300001-1080300720`; eval
`1080400001-1080400960`; native `1080500001-1080500060`; bootstrap
`1080600001`.
