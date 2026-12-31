> **Derived/historical summary overlay (entries below are historical lessons; not current authority; see `docs/research/METHODOLOGY.md`).** Verify each closed/negative claim against its original experiment artifact; candidate/cohort closure is not automatic mechanism exhaustion. Materially different reconsideration is allowed under the stage-aware methodology; fresh independent confirmation evidence is always required for strength/promotion claims.

# Negative results and lessons overlay

Canonical records:
- `ai-vault-scrabble/AI_Vault/RESEARCH_LOG.md` entries with CLOSED / NO GAIN /
  NO CANDIDATE / RETIRED_STOP verdicts.
- `ai-vault-scrabble/AI_Vault/ENGINEERING_LESSONS.md`
- `ai-vault-scrabble/AI_Vault/BUG_LEDGER.md`
- Closed experiment artifacts under `ai-vault-scrabble/AI_Vault/experiments/`.

Append a concise row when a mechanism is rejected or inconclusive:

| Date | Id | Mechanism | Why it failed / lesson | Evidence path | Reopen condition |
| --- | --- | --- | --- | --- | --- |

Do not delete or rewrite past failures. Historical closures remain valid for the
tested configuration/cohort; they are not automatic proof that an underlying
mechanism is exhausted. Reconsideration requires a recorded material difference
(representation/objective/evaluator/activation/foundation fix/complement/
distribution/compute) and a stage-appropriate exploration/development route;
any subsequent confirmation requires fresh independent evidence and prospective
criteria (`docs/research/METHODOLOGY.md`).

## 2026-12-25 session
- M1413 spatial candidate proposal from ranks 7-32 changed all 60 roots but paired terminal MP -0.053125 and spread -21.29; do not retune proposal formula on that cohort.
- M1414 bag-empty endgame-aware eval failed screen spread gate despite +2.5 pp MP point estimate; keep opt-in, do not claim strength.
- M1415 lacked outcome inference due timing audit failure; seeds 20303421-20303440 retired. Also seed-row pre-invocation marker ordering failed and is disclosed.
- M1416 observational bag-1-12 pre-endgame table fit degraded MP (-0.025) and spread (-9.675, CI excludes 0); do not retune this table/cohort.
- M1258-style uniform trial multiplication was already neutral; M1417 changes candidate width (12) not trials.
- M1418 did not confirm M1417 top-12 width (MP -0.0083, CI crosses zero; spread +11.25 CI crosses zero); M1417 positive screen was not replicated. Do not promote top-12 from the screen; seeds 20303484-20303543 consumed.
- M1419 equity_lead_floor=5.0 reduced small-noise overrides but regressed MP point estimate (-0.075) with spread -2.8 on 20 clusters; do not retune this floor on these seeds.

## 2026-12-27 session
- M1473/M1474 Pareto score/leave/exposure candidate pool after exact front-peeling clock repair: 20-cluster screen +0.0500 MP (CI crosses zero), 60-cluster confirmation +0.0042 MP (CI [-0.1000,+0.1083]), spread -4.850; closed without retuning. Seed blocks 20304313-20304332/20304334-20304393 consumed; smokes 20304333/20304394 retired.
- M1475 bagless-horizon endgame search on the champion court: 100/120-game panel candidate 44-0-76 vs control 48-0-72, MP -0.0333 (CI [-0.0833,+0.0167]), spread +0.192, 2.6x Search time; closed. Seeds 20304395-20304454 consumed; smoke 20304455 retired.
- M1476 full depth-2 6x4 static-equity inner evaluation: 100-cluster panel candidate 71-0-129 vs control 86-1-113, MP -0.0775 (CI [-0.1650,+0.0100]), spread -4.680, 3x Search time; closed. Seeds 20304456-20304555 consumed; smoke 20304556 retired.
- M1477 strict score-gain guard local diagnostic (reject equal-score lower-equity overrides): 35/320 decisions changed, mean held-out reference delta +0.0993, CI [-0.0974,+0.317]; development gate failed; no official seeds or code/default change.
- M1478 fresh conditional depth-2 proxy (bag<=14 or trailing) on 100 archived M1476 public roots, 4 paired static-equity terminal worlds/root: 17/100 action changes, MP -0.0025 (CI [-0.025,+0.015]), spread +0.950; closed without official seeds or default change.
- M1479 retrospective postmortem of 200 M1476 control games (86-1-113): phase net W/L bag31+ +40.29/-47.44, bag0 -11.36/-29.15; bingos>=50 per game W 2.80 vs 1.86, L 1.50 vs 2.88; native max-score regret mean 2.74/median 0 (18 missed 50+ of 428), Search 0 exchanges vs Macondo 14; 170 low-max-score turns (bag>=7). No new causal policy; EX-218 static exchange remains closed; no official seeds.
- M1480 majority-of-three independent depth-1 6x4 search ensemble on 48 fresh local roots: 4/48 action changes (unanimous 36, two-same 10, distinct 2), paired static-equity terminal proxy MP -0.00521 (CI [-0.03125,+0.01563]), spread -1.401; clock p95/max 410.6/1,091.2 ms passed but activation/MP gates failed; route closed without official seeds.
- M1481 equal-work two-stage adaptive trial allocation (2 each -> top4 -> top2, 24 trials) on 48 fresh local roots: 3/48 action changes; held-out 40-trial legacy reference delta -0.3558 (CI [-0.8629,0.0]); static-equity terminal proxy MP +0.00521 (CI [0,+0.01563]), spread -2.021; clock max 206.7 ms passed but activation/reference/MP gates failed; closed without official seeds.
- M1482 root-level exchange selection (champion + top-3 keep-leave exchanges, discovery selection on 4 worlds, holdout 4 worlds) on 48 fresh local roots: 32/48 actions changed to exchange; holdout MP +0.03906 (CI [-0.04167,+0.11979]), spread -2.854 (CI [-16.854,+11.094]); selection wall mean/max 1931/2639 ms over clock. CI/clock gates failed; route closed without official seeds.
- M1483 fixed-alpha lower-tail CVaR25 vs EV depth-1 selection on 48 fresh local roots: 7/48 action changes; held-out mean legacy delta -0.378 (CI [-1.499,+0.574]), held-out CVaR25 delta -0.294 (CI [-1.747,+1.134]); gates failed; closed without official seeds.
- M1484 T09 leaf-endgame enumeration feasibility on 20 fresh local bag1-3 roots: 0/20 roots complete within 2,000 ms (median wall 1,999.07 ms); bag3 48-92 splits processed 12-14, bag2 14-36 processed 11-16, bag1 6-8 processed all but completed 0-7. Route closed on current solver without official seeds.
- M1485 phase-conditioned static-equity softmax reply (top-8, T=6/4 by projected bag) inside champion depth-1 6x4 legacy rollout on 48 fresh local roots: 9/48 action changes; wall mean/p95/max 299.2/572.9/1596.2 ms clock passed; paired terminal proxy MP -0.02083 (CI [-0.06250,+0.01042]), spread -2.182 (CI [-9.682,+4.677]); MP/CI gates failed; closed without official seeds.
- Opening-geometry lead (post-Astra handoff): M1476 static horizon survived with opponent static-equity saved +0.6468, own next static-equity +0.0476, net +0.6944 points per switched fold-donor; independent preregistered greedy-continuation check on 60 fresh local deals gave opponent greedy saved +0.2000, own next greedy -0.2781, net -0.0781 (descriptive SE 0.2306) -> gate failed, stop defense-only opening-geometry work without retuning/official seeds.
- Leave-one close alternatives (fixed 18 M1476 roots, 4 paired worlds each): alt-minus-chosen terminal MP -0.0903 (CI [-0.2222,+0.0139]) static-equity continuation and -0.0347 (CI [-0.1944,+0.1042]) greedy continuation; both CIs cross zero, gate failed; leave-one lead closed without official seeds.
- Veto-triggered fresh-16 refinement exact finite-model diagnostic on all 213 M1476 bag1-6 plays: current 4-trial guarded loss mean 0.565642 vs veto-refine 0.484920 (improvement 0.080723/root) vs always-16 0.295777; veto trigger 0.290771. Root directions 21 improved, 69 worsened, 123 equal; preregistered root-direction gate failed, so route closed without retuning/official seeds.
- M1486 frozen M1373 WDL zero-shot validation on 2,212 eligible M1476 Macondo post-action states: logloss 0.5451 and accuracy 0.7319 passed but Brier 0.3500 failed preregistered <0.22 gate; constant-prior logloss 0.7114/Brier 0.4970; closed without retraining/official seeds.
- Evaluator decision: do not build a faster static-equity continuation proxy. M1478 ran 800 terminal continuations in 58.0 s, and local static-suffix screens did not predict external outcomes (M1382 +0.0156 local vs M1471 -0.050 / M1476 -0.0775 external; M1424 local gate +0.029 CI excludes zero, then M1425 transfer -0.0074). Proxy validity/transfer is the bottleneck, not speed; no official seeds reserved.
- Portfolio lesson: recent small Monte Carlo/evaluator modifications to the depth-1 6x4 champion are consistently neutral-to-negative externally despite positive noisy screens, while extra depth and extra trials also fail; do not spend another seed block on an underpowered micro-tweak without a materially new mechanism and credible power.
