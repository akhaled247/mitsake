# A121 last full-rack refill race: preregistration

**Tree node:** A121 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A121 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9390000001-9390000300`; at post-reply states
history>=2, bag>=8 record 13 public/own-rack features and label = whether the
actor receives the final 7-tile full refill of the game (last event where a
player plays seven tiles and draws seven from bag); fit ridge linear
probability alpha=10 no intercept. Frozen control predicts seat as current
score leader (`margin>=0`). Root action value averages predicted probability
that actor gets last full refill over 12 coherent public worlds after
candidate/refill/max-score reply; select guard-feasible frozen top-six action;
controls static-equity top and native champion.

## Holdout screen

120 fresh static-equity calibration games `9390100001-9390100120` measure
per-game seat prediction accuracy candidate vs score-leader control; paired
game bootstrap 95% CI seed `9390600001`. Gate: candidate accuracy higher with
CI lower>0. Then 60 fresh roots `9390200001-9390200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions),
native seeds `9390500001-9390500060`; selection worlds 12/root
`9390300001+root*12+w`, evaluation worlds 16/root `9390400001+root*16+w`.
Gate: candidate evaluation MP > native champion and paired root-cluster CI
lower>0 for candidate-minus-native MP. Report spread/MP, accuracy, switches,
timing; if gates pass add default-off
`SearchAgent(a121_last_refill=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9390000001-9390000300`; calib `9390100001-9390100120`; roots
`9390200001-9390200240`; selection `9390300001-9390300720`; eval
`9390400001-9390400960`; native `9390500001-9390500060`; bootstrap
`9390600001`.
