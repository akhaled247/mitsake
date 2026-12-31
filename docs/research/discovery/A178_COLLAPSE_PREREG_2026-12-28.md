# A178 risk of reply collapse: preregistration

**Tree node:** A178 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A178 outcomes.

## Mechanism (frozen)

Reply-collapse joint-risk model on 300 fresh static-equity training games
`1020000001-1020000300`. At post-reply actor states with history>=2, bag>=8,
and current margin > 0, compute maximum future adverse swing (drop from current
margin to minimum future actor margin) and final margin; collapse target = 1
iff max adverse swing >= 40 points and final margin <= 0, else 0. Features:
margin/50, square(margin/50), phase `min(4,bag//10)/4`, board_tiles/100, open
premium cells (DL/TL/DW/TW)/40. Ridge alpha=10 predicts collapse probability.

Root selection on 60 fresh leading roots from `1020200001-1020201000` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20; actor margin >=10; >=2
guard-feasible support actions). For each guard-feasible top-six support action
and each of 12 coherent selection worlds `1020300001+root*12+w`, apply action,
refill, opponent max-score reply; if actor is leading in resulting public view,
predict collapse risk. Action value = `static_equity - 15.0 * mean(predicted
collapse risk)`. Controls static-equity top and native champion seeds
`1020500001-1020500060`; evaluation worlds 16/root `1020400001+root*16+w`
under static continuation. Lost lead = final actor spread <= 0 from a leading
root. Gate: candidate mean lost-lead rate < static control; candidate MP >
native champion with paired root-cluster bootstrap 95% CI lower>0 (seed
`1020600001`). Report collapse Brier, lost leads, spread/MP, switches, timing;
if gates pass add default-off `SearchAgent(a178_reply_collapse=True)`
parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1020000001-1020000300`; calib `1020100001-1020100120`; roots
`1020200001-1020201000`; selection `1020300001-1020300720`; eval
`1020400001-1020400960`; native `1020500001-1020500060`; bootstrap
`1020600001`.
