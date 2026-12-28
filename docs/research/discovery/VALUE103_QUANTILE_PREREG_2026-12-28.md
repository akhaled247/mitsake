# VALUE-103 remaining-margin quantiles: preregistration

**Tree node:** VALUE-103 (parent A103), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before VALUE-103 outcomes.

## Mechanism (frozen)

Fit monotone quantiles of **remaining margin** (`terminal_spread -
current_margin`) at taus `{0.10,0.25,0.50,0.75,0.90}` conditional on leave and
open-lane count. Open lane count = number of board rows plus columns containing
at least one occupied cell and at least one empty cell; `lane = min(1,
lane_count/30)`. Candidate features = the 13 A103 public/own-rack post-reply
features plus `lane` and `leave_value/50 * lane`. Frozen control uses the same
13 features without the named lane signal. Both are fit by pinball-loss Adam
(1200 steps, lr 0.05) on 300 fresh randomized guarded-policy development games
`1230000001-1230000300`; guarded legal alternatives are randomized with logged
propensities and action support is held fixed. Prediction enforces monotone
quantiles by sorting the five predicted remaining-margin quantiles per state;
final-margin quantiles add the current margin, and integration across the
winning threshold with half tie credit is `mean(sigmoid(q_final/10))`, with
`sigmoid(0)=0.5`. Common-shape shifted-by-mean baseline: OLS mean predictor on
candidate features plus the five empirical training residual quantiles.

Calibration on 120 fresh static games `1230100001-1230100120` (history>=2,
bag>=8): CRPS proxy (twice mean pinball across taus, game-cluster bootstrap
95% CI seed `1230600001`) candidate vs control; gate candidate CRPS lower than
control with delta CI upper < 0. Also require ranked distribution loss
reduction >= 3% vs the common-shape shifted-by-mean baseline, and transfer F
> 0 using the nested median-prediction SSE F statistic
`((SSE_control - SSE_candidate)/2) / (SSE_candidate/(n-16))` on the same fresh
transfer calibration states.

Root selection on 80 fresh roots `1230200001-1230200080` (first80 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; bag-scope inherited from A103; >=2
guard-feasible support actions): guard-feasible top-six support actions valued
by mean candidate quantile utility over 12 common coherent public selection
worlds drawn before choice (`1230300001+root*12+w`), averaging unknown refills
and max-score replies without substituting the realized next rack. Controls
same-support 13-feature quantile baseline and native champion seeds
`1230500001-1230500080`; evaluation worlds 16/root
`1230400001+root*16+w` under static continuation. Gate: candidate eval MP >
feature-baseline MP; candidate eval MP > native champion; paired candidate-
minus-baseline MP root-cluster bootstrap 95% CI lower > 0; all 80 roots
complete. Report trigger counts for similar predicted means with unequal room,
CRPS/common reduction/F, spread/MP, switches, timing; if gates pass add
default-off `SearchAgent(value103_quantile_forecast=True)` parity/clock tests;
else close.

Seed bands exact-boundary checked before prereg: train
`1230000001-1230000300`; calibration `1230100001-1230100120`; roots
`1230200001-1230200080`; selection `1230300001-1230300960`; evaluation
`1230400001-1230401280`; native `1230500001-1230500080`; bootstrap
`1230600001`.
