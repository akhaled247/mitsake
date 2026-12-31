# A171 empirical swing kernel: preregistration

**Tree node:** A171 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A171 outcomes.

## Mechanism (frozen)

Empirical phase-conditioned future swing kernel on 300 fresh static-equity
training games `9930000001-9930000300`. Record post-reply actor states
(history>=2, bag>=8): current margin, phase bucket `min(4, bag_count//10)`, and
target final outcome 1/0.5/0. For each state store phase-conditioned future
net scoring increment `future_delta = final_margin - current_margin`. Candidate
win curve at margin `m`, phase `p`: mean over training increments D_p of
logistic kernel `sigmoid((m + d)/15.0)` (tie-aware, 0.5 at zero). Frozen
control: ridge alpha=10 on the three baseline public features
(margin/50, sqrt(unseen)/10, product) trained on the same 300 games.

Calibration on 120 fresh games `9930100001-9930100120` in the same state
filter: candidate vs control Brier score; gate candidate Brier lower. Root
selection on 60 fresh roots `9930200001-9930200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions):
guard-feasible top-six actions evaluated by mean candidate predicted win
probability over 12 coherent selection worlds after candidate, refill and
opponent max-score reply (`9930300001+root*12+w`). Controls static-equity top
and native champion seeds `9930500001-9930500060`; evaluation worlds 16/root
`9930400001+root*16+w` under static continuation. Gate: candidate Brier lower
than control; candidate eval MP > native champion with paired root-cluster
bootstrap 95% CI lower>0 (seed `9930600001`). Report Brier, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a171_swing_kernel=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9930000001-9930000300`; calib `9930100001-9930100120`; roots
`9930200001-9930200240`; selection `9930300001-9930300720`; eval
`9930400001-9930400960`; native `9930500001-9930500060`; bootstrap
`9930600001`.
