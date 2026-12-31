# RECOVERY-117 second-blank congestion pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-117 (parent A117); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer passed and blocked turns fell, but three-turn net gain was only
+0.06 points (<+2.0 gate) and spread was negative versus control; route
closed without integration.**

Cohort feasibility (validity-only scans, amended before policy outcomes):
first-turn holder deals yielded 10/30,000 seeds and a four-own-turn holder
search 13/263 holder games, versus 23/3,000 games for the adopted cohort —
the first qualifying both-blanks-held turn per static game at bag>=20.
Candidate value
`static_equity(a) - 10*kept_blanks(a) + E[blank_surplus(a)] - 3.0*E[dual_blocked_turns(a)]`;
additive wildcard comparator drops the congestion term.

Transfer (40 fresh static games `1387648801-1387648840`, 75 snapshots):
mechanistic MSE **507.8964** / MAE **13.4811** vs additive MSE **2668.4933** /
MAE **42.3867**; F **5.2540** → PASS >1.

Holdout: 60 fresh roots `1387617001-1387647000` (observed valid seed range
`1387617143-1387625270`; holders 26 player-0 / 34 player-1), 12 selection
worlds/root `1387648001-1387648720`, 16 evaluation worlds/root
`1387650001-1387650960`, native seeds `1387660001-1387660060`.

- Three-turn net: candidate **69.5698**, static control **69.5083** (gain
  **+0.0615**, gate >=+2.0 FAIL); additive **69.7563** (candidate − additive
  -0.1865); native **68.3490**.
- Blank surplus candidate **59.0781** vs control **60.6635** vs additive
  **59.3740** vs native **58.9375**. Dual-blocked turns candidate **0.2010**
  vs control **0.3208** vs additive 0.2083 vs native 0.2781.
- Eval spread: candidate **+30.2052**, static control **+30.4219** (negative
  vs control FAIL), additive **+30.8552**, native **+29.5708**. Candidate −
  native +0.6344 (descriptive CI [-5.4876,+7.1178]). MP candidate 0.6510 vs
  control 0.6427 vs additive 0.6521 vs native 0.6443.
- Switches vs control 24/60, vs additive 1/60, vs native 33/60; all roots have
  initial leave >=15 (both blanks held); all 60 roots complete; select mean
  22.32 s / max 54.17 s (8 workers); no integration, parity/clock claim, or
  default change.

Evidence: `RECOVERY117_DUALBLANK_PREREG_2026-12-28.md`,
`RECOVERY117_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery117_dualblank.py`.
