# VALUE-106 separate earned/conceded gross heads: preregistration

**Tree node:** VALUE-106 (parent A106), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before VALUE-106 outcomes.

## Mechanism (frozen)

Separate next-two-turn gross point heads vs single net point head on 300 fresh
randomized guarded-policy games `1270000001-1270000300` (top-six guard-feasible
legal alternatives randomized at bag>=20 with logged propensities; support
held fixed; static-equity below bag 20). At actor states (history>=2, bag>=8),
13 A103 post-reply features; targets from future history: actor gross = sum of
actor's next two move scores, opponent gross = sum of opponent's next two move
scores, net = own gross - opp gross. Candidate fits two ridge heads (alpha 10,
intercept): own-gross and opponent-gross separately, then differences once.
Control fits a single net head on the same 13 base features plus their 13
squares (equal 28-parameter budget including intercept). Gross baseline =
frozen training mean own/opp gross.

Calibration on 120 fresh static games `1270100001-1270100120` (history>=2,
bag>=8): candidate own and opponent gross MAE vs training-mean baseline (gate
both MAE reductions >=2%); candidate net MAE vs control single net head (gate
candidate lower); transfer F = control net MSE / candidate net MSE (gate
F >1.0; equivalently lower net MSE and positive transfer ratio). If prediction
gates pass, run 80 fresh roots `1270200001-1270200240` (first80 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions),
selection worlds 12/root `1270300001+root*12+w` averaging unknown refills before
choice without using realized next rack, evaluation worlds 16/root
`1270400001+root*16+w`, native seeds `1270500001-1270500080`. Retained A106
policy gate: candidate eval spread > native with paired root-bootstrap 95% CI
lower>0; all 80 roots complete. If prediction gates fail close fail without
policy evaluation or band extension. Report gross/net MAEs, F, spread/MP,
switches, timing; if all gates pass add default-off
`SearchAgent(value106_gross_split=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1270000001-1270000300`; calibration `1270100001-1270100120`; roots
`1270200001-1270200240`; selection `1270300001-1270300960`; evaluation
`1270400001-1270401280`; native `1270500001-1270500080`; bootstrap `1270600001`.
