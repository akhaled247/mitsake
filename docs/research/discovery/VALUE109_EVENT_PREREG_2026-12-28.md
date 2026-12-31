# VALUE-109 two-round event hazards and continuation pricing: preregistration

**Tree node:** VALUE-109 (parent A109), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before VALUE-109 outcomes.

## Mechanism (frozen)

Fit competing three-class event hazards `{sub15, ordinary, bingo}` for each seat
through two rounds on fresh randomized guarded games. Events: bingo = play
using seven tiles; otherwise sub15 = play score `<15`; otherwise ordinary.
From each decision snapshot (history>=2, bag>=8) record the 13 post-reply
public/own-rack features and labels for the actor's next two moves
(`own_r1`,`own_r2`) and rival's next two moves (`riv_r1`,`riv_r2`), requiring
all four future moves; also record their actual move scores. Training:
300 fresh randomized guarded games `1323352001-1323352300` (bag>=20 chooses
uniformly among guard-feasible top-six plays with logged propensities; static
continuation below bag20). Fit four separate L2=1.0 multinomial-logistic
models (same Newton solver as A109) on the 13 features: own-r1, own-r2,
rival-r1, rival-r2. Event-specific point prices are training mean actual move
scores per position and class. Pooled-rates control is one global class prior
pooled over all four event positions with the same class prices (no features,
no seat/round distinction).

Calibration on 120 fresh static games `1323354001-1323354120`: event log loss
(candidate four-position average vs pooled prior) and realized two-round
differential prediction error. Predicted continuation differential
`EV2 = EV(own_r1)+EV(own_r2)-EV(riv_r1)-EV(riv_r2)` using position-specific
class probabilities and class prices; pooled control uses pooled class
probabilities. Actual row target `Y2 = sum(actual own two scores) - sum(actual
rival two scores)`. Prediction gates: event log loss at least **3% lower**
than pooled rates with paired game-cluster bootstrap 95% CI upper <0; realized
two-round differential MAE lower than pooled control with paired CI upper <0;
transfer F (pooled/candidate two-round differential MSE) >1.0. If prediction
gates fail, close fail without policy stage.

## Holdout policy screen

60 fresh valid roots from `1323356001-1323356600` (static prefixes plies
3,5,7,9,11,13; bag>=20, opponent rack>0, >=2 guard-feasible top-six support
plays), native seeds `1323367001-1323367060`, selection worlds 12/root
`1323365001+root*12+w`, evaluation worlds 16/root `1323366001+root*16+w`.
Selection averages unknown refills over common public worlds before choice:
apply candidate action; if not game over apply opponent max-score reply and
compute post-reply features; candidate action value = immediate action score -
opponent reply score + predicted `EV2`; terminal states use actual differential.
Frozen control selects guard-feasible static-equity top (A109 control); native
champion also compared. Evaluation: terminal spread under static-equity
continuation, MP, and realized two-round differential over the root round and
next own-reply round (root actor score + next actor static score - opponent
reply scores; missing post-terminal turns zero). Gates: event log loss and Y2
MAE prediction gates above; retained A109 policy gates: candidate mean spread
> static control and > native champion, paired root-bootstrap 95% CI lower >0
for candidate-minus-native spread, and all 60 roots complete; plus realized
two-round differential mean candidate > static control. Bootstrap seed
`1323368001` (20,000 resamples). Report log loss, Y2 errors, F, spreads/MP,
two-round differentials, trigger/risk diagnostics, switches, timing. If all
gates pass add default-off opt-in SearchAgent option with parity/clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (all in collision-free gap
`1323351336-1323388256`): train `1323352001-1323352300`; calibration
`1323354001-1323354120`; roots `1323356001-1323356600`; selection
`1323365001-1323365720`; evaluation `1323366001-1323366960`; native
`1323367001-1323367060`; bootstrap `1323368001`.
