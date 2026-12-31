# A116 blank conversion timing: preregistration

**Tree node:** A116 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A116 outcomes.

## Mechanism (frozen)

Fresh 300 static-equity games `9320000001-9320000300`; own-turn states
history>=2, bag>=8 record 13 public/own-rack features and target first future
own turn where rack no longer retains a blank (`?`) within three turns
(censored4); rows require three future turns. Ridge alpha=10 no intercept
freezes blank-holding-time predictor. Root candidate action value averages
over 12 common coherent public worlds after candidate/refill/max-score reply:
`static_equity(action) - 3.0 * predicted_blank_hold_turns`; select
guard-feasible frozen top-six action. Frozen control selects static-equity
top; native champion compared.

## Holdout screen

60 fresh roots `9320200001-9320200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9320500001-9320500060`; selection worlds 12/root `9320300001+root*12+w`,
evaluation worlds 16/root `9320400001+root*16+w` under static continuation.
Gate: candidate eval spread > native and static control in mean with paired
CI lower>0 for candidate-minus-native; and candidate mean blank-free future
actor turns over next two static plays at least control. Report spread/MP,
blank-free turns, switches, train MAE, timing; if gates pass add default-off
`SearchAgent(a116_blank_timing=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9320000001-9320000300`; roots `9320200001-9320200240`; selection
`9320300001-9320300720`; eval `9320400001-9320400960`; native
`9320500001-9320500060`; bootstrap `9320600001`.
