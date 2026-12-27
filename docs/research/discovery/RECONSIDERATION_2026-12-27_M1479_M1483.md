# Bounded reconsideration after M1479-M1483 (2026-12-27)

**Trigger.** `discovery_tools.py triggers` reports high severity after
M1479-M1483: 0 accepted in the last 10 evaluated records (M1473-M1483), 9
consecutive no-advance outcomes (M1474-M1478, M1480-M1483), four
screen-to-confirmation failures, and repeated closed `candidate_width` /
`depth2_search`. No experiment, engine change, default change, or official
seed reservation is made here.

## New local evidence since the previous reconsideration

| ID | Mechanism | Development result |
| --- | --- | --- |
| M1479 | Retrospective postmortem of 200 M1476 control games | Replicates M1464: early bag31+ net +40.3 W / -47.4 L, bag0 -11.4 / -29.2, bingos>=50 W 2.80 vs 1.86 and L 1.50 vs 2.88; max-score regret mean 2.74/median 0; Search 0 exchanges vs Macondo 14. No new causal policy. |
| M1480 | Majority of three independent depth-1 6x4 searches | 4/48 action changes (<5 gate); terminal proxy MP -0.0052 (CI [-0.0313,+0.0156]); clock passed. Closed. |
| M1481 | Equal-work two-stage adaptive trial allocation | 3/48 action changes (<8); held-out 40-trial reference delta -0.356 (CI [-0.863,0.0]); proxy MP +0.005; clock passed. Closed. |
| M1482 | Root-level exchange selection with discovery/holdout terminal playouts | 32/48 action changes to exchanges; holdout MP +0.039 (CI [-0.042,+0.120]), spread -2.854; selection wall mean 1.93 s / max 2.64 s over clock. Closed. |
| M1483 | Fixed-alpha lower-tail CVaR25 vs EV | 7/48 changes; held-out mean delta -0.378 (CI [-1.499,+0.574]), CVaR25 delta -0.294 (CI [-1.747,+1.134]). Closed. |

The five diagnostics covered variance/ensemble aggregation, adaptive compute
allocation, exchange roots, and risk-sensitive selection. All failed their
preregistered development gates; none justifies official seeds or a default
change.

## External source check (2026-12-27)

Verified via GitHub REST API metadata/PR bodies and bounded web search:
- Macondo PR #604 (merged 2026-12-05): rollout endgames searched only when
  starting bag is small; greedy playout did not count going-out bonus;
  `leafbag`/`leafplies` options; 30 positions bag2-7 showed 1-ply/2-ply leaf
  search improving agreement with exact solves (97.3%/99.0% vs 93.7% greedy)
  at 10x/17x time vs static. PR #625 (merged 2026-12-08): enumerate all
  possible endgames for bag-emptying plays (`leafenum`), 35/36 top-play
  accuracy vs 28/36 sampled on 36 positions with 1-3 in bag.
- Macondo v1.0.x notes and author posts: Bayesian rack inference (51.9% vs
  BestBot), default pre-endgame table, and a transformer static evaluator
  (`macondo-tf`, ~6 ms GPU) reported around 57.65% vs HastyBot.
- Zeroberry 2026-12-22 write-up: AlphaZero-style learned retrieve/rerank
  models with common-random-numbers lookahead and sequential-halving search;
  claims 58.3% vs HastyBot and 51.7% vs macondo-tf.
- Magpie announcement: speed and diverse candidate plays (length, placement,
  risk); no inspectable implementation in this bounded check.

These are external descriptions/claims, not reproduced Mitsake strength.

## Divergent candidates and dispositions

1. **Leaf endgame search / going-out-aware rollout terminal evaluation.**
   Mitsake already has opt-in `endgame_aware_eval` (M1414 screen: MP +0.025
   CI crosses, spread -3.275; closed), `bagless_horizon_endgame` (M1475
   external -0.0333 MP; closed), and exact threshold-6 dispatch; Macondo's
   leaf enum targets bag-emptying plays with 1-3 tiles in bag. Applying
   enumeration to current champion would reopen the endgame family with rare
   states and high clock cost, while prior bagless/endgame attempts all
   failed external or clock gates. **Deferred; no new seed route.**
2. **Bayesian opponent-rack inference / history conditioning.**
   Strong external motivation (Macondo inference bot 51.9% vs BestBot;
   full-rack oracle only ~62%), but Mitsake's posterior family has extensive
   negative or inconclusive evidence (M1390 retained-rack posterior worse
   Brier, M1421 LEVEL5 tile Brier worse than T=3, EX-243/244/257/258/259
   posterior/search variants closed or crushed). A new route requires a
   calibrated posterior on fresh Macondo public histories plus a depth-1
   integration and clock model, not a small tweak. **Deferred as a larger
   source-backed project; no seed route yet.**
3. **Learned static evaluator / policy distillation.** External 2025-2026
   engines (FastMLBot/macondo-tf, Zeroberry) demonstrate large gains from
   learned evaluators; Mitsake has `torch` CPU installed but no authorized
   training compute/GPU and prior compact learned evaluators/gates failed
   (M1360, M1373, M1379, M1380, M1424, M1425, M1426). Fresh development
   would need an owner resource/data decision and a bounded offline pilot
   before any engine route. **Deferred pending resource authorization.**
4. **Adaptive/sequential-halving root allocation with CRN.** M1481's
   equal-work two-stage allocation selected worse held-out reference value
   (-0.356) at 3/48 changes; M1466/M1468 common-rack sampling failed
   confirmation. The external Zeroberry/Macondo use of CRN assumes broad
   value approximations and large compute; no evidence survives here.
   **Rejected as immediate seed route.**
5. **Pre-endgame table / PEG or candidate diversity.** M1416 fitted
   pre-endgame table regressed; PEG1 family M-797-803 had resource/scheduling
   failures; diversity candidate abstraction EX-262 was -42.6 spread with
   compute mismatch. **Rejected.**

## Outcome

No candidate has credible expected effect and power under current Mitsake
assets without reopening closed families or obtaining a materially new
resource (large learned-evaluator/rack-inference training or substantially
more external game compute). No official seed block is reserved; `20304557`
remains the next unused official seed if a justified future route is
registered. Existing gates, defaults, and all consumed/retired seed
dispositions remain unchanged. The research phase remains at the documented
platform plateau; any future move should start with an owner-authorized
resource decision or a genuinely new calibrated mechanism, not an
underpowered micro-tweak.
