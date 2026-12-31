# SPACE-G01 equal-score placements outside the six: fixed local screen preregistration

**Tree node:** SPACE-G01 (parent G01), exclusive experiment-tree queue.
**Stage:** original fixed G01 local screen only (bag>=20, static continuation
evaluation); no Macondo panel, official seeds, promotion, or default change in
this node. Frozen before SPACE-G01 outcomes. The G01 selector itself is the
existing default-off `SearchAgent(g01_same_score_geometry=True)` mechanism
(same raw score and physical spend, 32 common opponent racks, shrink z=0.25).

## Mechanism (frozen)

Roots are static-equity prefixes plies cycling `(3,5,7,9,11,13)` at `bag>=20`
with at least two guard-feasible top-six support plays; 60 roots
`1327440001-1327441200` (first 60 valid). Incumbent is the champion
`SearchAgent.choose` guarded base play (G01 flag off). Candidate is
`native_g01_geometry_alternative(view, incumbent, seed=1400000000+root_index)`
(all same-score/same-spend placements, including outside the six; fallback to
incumbent when incomplete/no switch). Switched candidates are classified
inside-six (move key in the frozen top-six support) or outside-six. The
within-six comparator picks, among top-six tied alternatives (same score and
spent signature), the one minimizing mean maximum opponent reply score over
the 12 selection worlds. Static-equity top is also compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1327450001-1327450040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1327452001 + (game_seed-1327450001)*36 + ordinal*12 + w`). Target is actor
legal move count after two opponent replies in the actual game (0 if ended).
Mechanistic prediction: mean mobility over 12 public worlds (snapshot static
move, reply, actor move, reply, then count). Comparator: current mobility at
the snapshot (raw anchor/mobility count ignoring transitions). Gates:
mechanistic MAE at least **5% lower** than comparator and transfer F
(comparator/mechanistic MSE) **>1.0**. If either fails, close fail without
policy evaluation.

## Holdout screen

Selection worlds 12/root `1327451001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1327460001 + root_index*16 + w` under static continuation.
Evaluate incumbent (control), candidate, within-six comparator, static top,
and native champion MP/spread. Report outside-six switches and their spread
contribution separately (roots where the candidate switch is outside-six:
candidate-minus-incumbent spread on those roots), plus inside-six switches.

Gates: transfer gates above; candidate spread > incumbent and > static top in
mean; paired candidate-minus-incumbent spread bootstrap 95% CI lower >0
(seed `1327470101`, 20,000 resamples); switches >=4% of roots; candidate moves
legal with identical score/spend whenever switched; all 60 roots complete.
No Macondo panel is run in this node regardless of outcome (fixed screen
first); a pass would only justify a separate panel decision. If gates fail,
close without integration or default change.

Seed bands exact-boundary checked before prereg (collision-free gap
`1327439001-1327470200`): roots `1327440001-1327441200`; transfer games
`1327450001-1327450040`; selection `1327451001-1327451720`; transfer worlds
`1327452001-1327453440`; evaluation `1327460001-1327460960`; native
`1327470001-1327470060`; bootstrap `1327470101`.
