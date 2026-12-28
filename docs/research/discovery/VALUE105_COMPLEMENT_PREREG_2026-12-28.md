# VALUE-105 kept-pair complement loss: preregistration

**Tree node:** VALUE-105 (parent A105), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before VALUE-105 outcomes.

## Mechanism (frozen)

Kept-pair complement interaction model on 300 fresh randomized guarded-policy
games `1260000001-1260000300` (legal top-six guard-feasible alternatives
randomized at bag>=20 with logged propensities; action support held fixed;
static-equity continuation below bag 20). At actor states (history>=2, bag>=8)
construct:
- 3 baseline public features (margin/50, sqrt(unseen)/10, product),
- 378 unordered rack-pair marginal counts (letters+blank, scaled by 1/7),
- 3 one-hot unseen-supply bins (low <=20, mid 21..45, high >45),
- 378 pair × centered unseen-supply interactions (`bin_id - 1`, scaled 1/7)
  shrunk by `1/(1+sqrt(training_pair_state_frequency))`.

Candidate = base + pair marginals + supply bins + shrunk centered interactions;
frozen control uses the same base + pair marginals + supply bins WITHOUT the
named interaction signal. Both ridge alpha=10.0 with intercept. This centers
pair interaction by unseen complement supply within the root and shrinks
sparse interactions by training counts; contrasts marginal pair+supply model.

Calibration on 120 fresh static games `1260100001-1260100120` (history>=2,
bag>=8): candidate vs control terminal-spread MAE with paired game-cluster
bootstrap 95% CI (seed `1260600001`). Within-pair absolute error is computed
over active rack-pair cells with at least 5 calibration states, separately in
low supply stratum (unseen <=20) and high supply stratum (unseen >20); gate
candidate within-pair error reduction >=3% in BOTH strata. Transfer F = partial
F from SSE reduction with df difference 378 and denominator df `n - candidate_dim`;
gate F >0. Retain A105 prediction gate: candidate MAE lower than marginal
pair+supply control with paired CI upper <0.

If prediction gates pass, run 80 fresh roots `1260200001-1260200240` (first80
valid; static prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support
actions), 12 common selection worlds per root `1260300001+root*12+w` averaging
unknown refills before choice, evaluation worlds 16/root
`1260400001+root*16+w`, native seeds `1260500001-1260500080`. Policy gate:
candidate eval spread > native with paired root-bootstrap 95% CI lower>0; all
80 roots complete. If prediction fails, close fail without policy stage or band
extension. Report within-pair errors, F, MAE, spread/MP, switches, timing; if
gates pass add default-off `SearchAgent(value105_pair_complement=True)`
parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1260000001-1260000300`; calibration `1260100001-1260100120`; roots
`1260200001-1260200240`; selection `1260300001-1260300960`; evaluation
`1260400001-1260401280`; native `1260500001-1260500080`; bootstrap `1260600001`.
