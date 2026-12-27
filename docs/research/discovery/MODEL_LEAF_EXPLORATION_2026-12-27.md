# Model-leaf exploration/development notes (2026-12-27)

**Stages:** EXPL-1487 and EXPL-1488 are `exploration`; DEV-1489 is
`mechanism_development`. All are public-information-only local diagnostics; no
official seeds, engine/default edits, or strength/adoption claims. Lightweight
records were validated with `reliability_gate.py check-record`.

## Frozen M1373 WDL model: decision-state signal (EXPL-1487, EXPL-1488)

- EXPL-1487 (`M1476` control, 2,412 pre-move Search decisions, public owner map
  reconstructed with zero errors): logloss **0.5911**, accuracy **0.7073**,
  Brier **0.3816** vs constant prior 0.7115/0.4969.
- EXPL-1488 replicated on untouched released controls:
  - `M1474`: 1,461 rows, logloss **0.4988**, accuracy **0.7536**, Brier 0.3233.
  - `M1475`: 1,458 rows, logloss **0.5031**, accuracy **0.7517**, Brier 0.3212.
- Phase pattern was consistent: bag0 logloss 0.169-0.341 / accuracy
  0.90-0.94; bag1-6 0.308-0.451 / 0.82-0.86; early bag31+ weakest
  0.582-0.675 / 0.63-0.69.
- This is an exploratory public-state signal (orientation/feature caveats
  recorded); it is not a move-value or strength result.

## Mechanism probe DEV-1489: late-game model leaf after one opponent reply

- Cohort: 30 deterministic unique-deal roots from M1474 control Search
  decisions at bag 1-6; champion six-play equity support; 4 hidden worlds per
  candidate leaf.
- Mechanism: apply candidate; deterministic native max-score opponent reply;
  evaluate frozen M1373 WDL (Pwin + 0.5 Pdraw) at the resulting pre-move state
  for our next turn, or terminal outcome if over; choose best mean with the
  score guard.
- Result: **10/30** actions changed; paired static-equity terminal proxy MP
  delta **-0.00833** (95% CI **[-0.0250, 0.0]**), spread delta **+0.025**
  (CI [-2.408, +2.533]); candidate wall mean **619.5 ms**, max **2,820.5 ms**
  (development timing only, over 2 s on some roots).
- Development disposition: no positive paired proxy signal; do not advance
  this frozen-model leaf configuration without a materially different
  evaluator/representation or a positive independent signal. Prior M1379/M1424
  action-transfer failures plus this probe make deployment unsupported.

Records: `docs/research/reliability/records/EXPL-1487.json`,
`EXPL-1488.json`, `DEV-1489.json`; artifacts `EXPL1487_decision_state_probe.json`,
`EXPL1488_cross_cohort_probe.json`, and `M1489_development_probe.json`.
