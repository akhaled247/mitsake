# A180 phase transition recalibration: preregistration

**Tree node:** A180 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A180 outcomes.

## Mechanism (frozen)

Phase-transition recalibration on 300 fresh static-equity training games
`1070000001-1070000300`. Record post-reply actor states (history>=2, bag>=8)
with current margin and `future_delta = final_margin - current_margin` by hard
phase bucket `min(4, bag_count//10)`. Predicted win probability at margin `m`
and bag `b`: mean logistic kernel `sigmoid((m+delta)/15.0)` over training
deltas in a phase bucket. Control uses hard bucket
`min(4, bag_count//10)`. Candidate blends all phase buckets with Gaussian
weights `exp(-0.5*((b/10 - k)/0.8)^2)` over bucket centers k=0..4, normalized,
to remove hard bucket-boundary discontinuities.

Calibration on 120 fresh games `1070100001-1070100120` in the same state filter,
restricted to boundary-adjacent bag counts `{9,10,19,20,29,30,39,40}`: Brier
candidate vs hard control; gate candidate boundary Brier lower. Root selection
on 60 fresh roots `1070200001-1070200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions): guard-feasible
top-six actions evaluated by mean candidate smoothed win probability over 12
coherent selection worlds after candidate, refill and opponent max-score reply
(`1070300001+root*12+w`). Controls static-equity top and native champion seeds
`1070500001-1070500060`; evaluation worlds 16/root `1070400001+root*16+w`
under static continuation. Gate: candidate boundary Brier lower than control;
candidate eval MP > static control with paired root-cluster bootstrap 95% CI
lower>0 (seed `1070600001`). Report boundary Brier, spread/MP, switches,
timing; if gates pass add default-off
`SearchAgent(a180_phase_transition=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1070000001-1070000300`; calib `1070100001-1070100120`; roots
`1070200001-1070200240`; selection `1070300001-1070300720`; eval
`1070400001-1070400960`; native `1070500001-1070500060`; bootstrap
`1070600001`.
