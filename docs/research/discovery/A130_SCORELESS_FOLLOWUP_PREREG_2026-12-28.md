# A130 scoreless sequence pressure follow-up: preregistration

**Trigger:** A130 census found 30/1000 blocked-midgame opportunities (>=20
trigger) in `9510200001-9510201000`; closed 4 bag<20, 953 not blocked, 13
no feasible, 0 unreached.

## Follow-up (frozen before labels)

Fresh 300 static-equity games `9510000001-9510000300`; post-reply states
history>=2, bag>=8 record 13 public/own-rack features and label = game ends
within next 4 plies of state (premature termination risk). Ridge alpha=10
linear probability candidate vs margin+bag 3-feature control. Fresh 120
calibration games `9510100001-9510100120`: paired game bootstrap Brier 95% CI
(seed `9510600001`). Gate 1: candidate Brier lower than control with CI upper
<0. If Gate 1 fails, close without MP policy claim. If it passes, evaluate
blocked-state selector (value = static_equity - 3*predicted termination risk)
vs static-equity control and native champion on fresh blocked roots from
`9510400001-9510404000` (first >=20 blocked opportunities), selection 12 /
evaluation 16 worlds static continuation; Gate 2: positive blocked-state MP
vs native with paired CI lower>0. No retuning, expansion, integration, panel,
official seeds, or default change; fresh seed bands exact-boundary checked.
