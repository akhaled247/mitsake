# A179 distributional ambiguity: preregistration

**Tree node:** A179 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A179 outcomes.

## Mechanism (frozen)

Uncertainty-set robust selector on 300 fresh static-equity training games
`1050000001-1050000300`. At post-reply states (history>=2, bag>=8), record
current margin and `future_delta = final_margin - current_margin` by phase
bucket `min(4, bag_count//10)`. Predicted win probability at margin `m`, phase
`p` = mean logistic kernel `sigmoid((m+delta)/15.0)` over training deltas in
phase `p`; kernel standard error = sample std of kernel values / sqrt(n_p).
Candidate action value uses a calibrated 90% lower confidence bound
`LCB = max(0, p - 1.2815516 * SE)` as the robust outcome-tail estimate.
Control is static-equity top among guard-feasible support actions.

Root selection on 60 fresh roots `1050200001-1050200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions evaluated by mean LCB over 12 coherent selection
worlds after candidate, refill and opponent max-score reply
(`1050300001+root*12+w`). Native champion seeds `1050500001-1050500060`;
evaluation worlds 16/root `1050400001+root*16+w` under static continuation.
Roots are split into 3 contiguous blocks of 20 root indices; block MP is mean
root eval MP in the block and worst-block MP is the minimum across the 3
blocks. Gate: candidate worst-block MP > static control worst-block MP;
candidate overall eval MP >= static control overall eval MP; all roots
complete. Report block MP, overall MP/spread vs native, calibration Brier,
switches, timing; if gates pass add default-off
`SearchAgent(a179_ambiguity_set=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1050000001-1050000300`; calib `1050100001-1050100120`; roots
`1050200001-1050200240`; selection `1050300001-1050300720`; eval
`1050400001-1050400960`; native `1050500001-1050500060`; bootstrap
`1050600001`.
