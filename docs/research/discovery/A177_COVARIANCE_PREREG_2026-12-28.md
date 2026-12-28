# A177 draw shock covariance: preregistration

**Tree node:** A177 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A177 outcomes.

## Mechanism (frozen)

Draw-shock covariance model on 300 fresh static-equity training games
`1000000001-1000000300`. Record post-reply actor states (history>=2, bag>=8) by
phase bucket `min(4, bag_count//10)` with current margin, own future scoring
`final_own - current_own`, rival future scoring `final_rival - current_rival`,
and differential `future_delta = own_future - rival_future`. Per phase estimate
mean own/rival/differential, marginal variances `var_own`, `var_rival`, and
sample covariance `cov(own, rival)`. Candidate differential variance =
`max(25, var_own + var_rival - 2*cov)`; independent control variance =
`max(25, var_own + var_rival)` (ignores covariance). Both use candidate mean
differential and integrate over phase buckets.

Calibration on 120 fresh games `1000100001-1000100120` in the same state
filter: Gaussian negative log-likelihood of observed future differential under
candidate vs independent variance with same mean; gate candidate NLL lower.
Root selection on 60 fresh roots `1000200001-1000200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions evaluated by mean candidate win probability
`sigmoid(1.702*(margin+mean_delta)/sqrt(var_delta))` over 12 coherent selection
worlds after candidate, refill and opponent max-score reply
(`1000300001+root*12+w`). Controls static-equity top and native champion seeds
`1000500001-1000500060`; evaluation worlds 16/root `1000400001+root*16+w`
under static continuation. Gate: candidate differential-variance NLL lower
than control; candidate eval MP > native champion with paired root-cluster
bootstrap 95% CI lower>0 (seed `1000600001`). Report NLL, variances, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a177_draw_covariance=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1000000001-1000000300`; calib `1000100001-1000100120`; roots
`1000200001-1000200240`; selection `1000300001-1000300720`; eval
`1000400001-1000400960`; native `1000500001-1000500060`; bootstrap
`1000600001`.
