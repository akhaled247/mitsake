# Strategic reconsideration after M1474-M1477 (2026-12-27)

**Trigger:** `discovery_tools.py triggers` reported `triggered: true`,
`highest_severity: high`: zero accepted outcomes in the last 10 evaluated
records (M1465-M1477), four consecutive no-advance outcomes, four
screen-pass-to-confirmation-failure pairs (M1417/1418, M1451/1460, M1466/1468,
M1473/1474), and repeated closed direction `depth2_search`. No experiment,
engine edit, default change, or seed reservation is made by this record.

## Bottleneck statement (evidence)

The champion depth-1 6x4 legacy policy is near a local plateau against pinned
Macondo Zig v1.0.8 `go auto`. Recent candidate changes either failed external
confirmation after noisy small screens or were neutral-to-negative in larger
panels: M1474 Pareto confirmation +0.0042 MP (CI [-0.1000,+0.1083], spread
-4.850), M1475 bagless-horizon endgame -0.0333 MP (CI [-0.0833,+0.0167],
2.6x Search time), M1476 depth-2 static-equity -0.0775 MP (CI
[-0.1650,+0.0100], 3x Search time), M1477 strict score-gain guard local
reference +0.0993 points/decision with view-cluster CI [-0.0974,+0.317].
Older confirmed failures include top-12 width, opponent-leave utility,
common-rack pairing, and both depth-2 families. Uniformly larger candidate
counts/trials were neutral or negative, and exact over-deep endgame search
exceeded practical budgets.

## Divergent candidates considered (before criticism)

1. **Match-point / nonlinear utility reformulation:** rank roots by empirical
   win/loss or risk-sensitive tail utility instead of mean spread, aiming at
   the primary MP endpoint rather than spread.
2. **Cross-domain selective-computation transfer:** use OCBA / EVSI-style
   allocation (T01/T03 in the local transfer library) to spend extra paired
   trials only on decisions whose top-two uncertainty can change action.
3. **Opponent/reply-model or guard modification:** replace max-score rollout
   replies with static-equity/Macondo-calibrated replies, or eliminate
   equal-score lower-equity rollout overrides with a strict score-gain guard.
4. **Eliminate the weak evaluation bottleneck with exact/horizon endgame
   search or learned evaluators:** run bounded exact/anytime horizon search or
   train a compact static value evaluator.
5. **Automated local program search (T07):** use a deterministic evaluator and
   heldout roots to evolve a small heuristic/rule family.

## Cheap evidence and disposition

- **Win-probability / WDL reformulation:** an outcome-blind local shared-rack
  check on 20 fresh roots found a smooth monotone win-probability transform
  selected the same guarded action as mean spread on 20/20; discrete empirical
  WDL selected a different action on only 2/20. Prior M1381/M623/M626/M780
  evidence is mixed-to-negative; expected effect is below detectable size.
  **Rejected as immediate seed route.**
- **Selective extra trials:** M1184 (32-trial selected arm) changed 2/10
  actions with +0.092 heldout points and failed its +1.0 gate; M1258 6x64,
  M1465 6x16, and M1446/other allocation attempts were neutral or negative.
  **Rejected; no new evidence that extra-trial allocation changes large-effect
  decisions.**
- **Opponent reply/static-equity or exposure utility:** a fresh local probe
  showed static-equity opponent reply changed 1/20 guarded choices, exposure
  penalty changed 0/20, and M1477 strict guard had only a 0.1-point point
  estimate with CI crossing zero. **Closed on these views.**
- **Endgame exact/horizon and learned evaluators:** M805 exact completion
  1/8 at six seconds, M1407 exact integration gate failed, M1475 horizon
  failed, and prior compact learned models/transfer gates (M1373/M1379/
  M1380/M1424-M1426) failed. **Rejected.**
- **Automated program search:** prior evidence lacks a cheap evaluator
  calibrated to Macondo strength; local terminal proxies are noisy and prior
  proxy positives did not transfer externally. **Deferred; no new seed spend.**

## Outcome

No new official seed reservation or engine/default change is selected at this
boundary. The plateau is caused by low expected effect size of available local
policy modifications plus insufficient power of affordable Macondo panels for
tiny effects, and by exhaustion of existing source-backed mechanisms under
current assets. Further progress requires either a materially new mechanism
with a credible larger effect, a new authorized evaluator/data asset, or a
strategic owner resource decision; repeating closed variants on fresh cohorts
without such evidence would be underpowered seed spending. Existing gates,
defaults, and historical artifacts remain intact and all official seed blocks
through `20304556` remain in their recorded ledger dispositions.
