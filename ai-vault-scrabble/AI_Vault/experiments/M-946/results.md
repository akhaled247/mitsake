# M946 pre-M936 versus bagless-playout-corrected screen

Twenty paired game seeds; exploratory only. Both arms used NWL23 and Macondo v0.13.9 SIMMING_BOT. Each candidate received eight depth-two trials under a 6,000 ms cap; both arms used one native search worker.

Paired spread delta (bagless-playout-corrected minus pre-M936): **24.25 points/game**, 95% CI [-16.11, 64.61].

Geometric thinking-wall ratio: **1.093**, two-sided 95% log-ratio interval [1.018, 1.174], one-sided 95% upper 1.159.

Exploratory advance gate: **False** (one-sided 95% thinking-time ratio upper ≤1.05, paired spread point delta ≥0, 95% lower bound >−35, absolute treatment mean >−40 and score rate ≥.20). Passing permits designing a separate fresh seat-swapped confirmation; it is not promotion evidence.

Raw per-game and per-decision metrics, work totals, and hashes are in `analysis.json`. No champion/default change is authorized.

## Independent recomputation

An independent calculation from the twenty raw paired `panel.json` files reproduced the preregistered spread and thinking-wall statistics exactly; details and input hashes are in `independent_reanalysis.json` and the calculation is reproducible with `mitsake/scripts/m946_independent_reanalysis.py`.

The treatment's paired spread estimate is +24.25 points/game, but its 95% CI [-16.11, +64.61] includes zero. Mean absolute spread was +11.35 for treatment (95% CI [-26.62, +49.32]) and -12.90 for control (95% CI [-68.09, +42.29]); score rates were 50% and 40%. Treatment's Mitsake thinking-wall ratio was 1.093 (two-sided 95% CI [1.018, 1.174], one-sided 95% upper 1.159), indicating a measured slowdown under this screen. The screen failed its registered advance gate because its one-sided time-ratio upper bound exceeded 1.05. No independent confirmation or promotion is justified.

## Exploratory trajectory diagnosis (post-hoc)

An audit of the first paired-path divergence found 15/20 seeds first differed on a `macondo-simming` move, 1/20 first differed on a Mitsake move, and 4/20 stayed aligned through the shorter game. There were 119 Mitsake decisions from identical logged board, score, bag-size, rack-size, and acting-rack states before those first divergences. Their descriptive mean decision times were 567.0 ms control and 574.6 ms treatment (row-level geometric ratio 1.012). Aggregating matched-prefix times by seed gives ratio 1.018 (post-hoc paired-seed 95% t interval [1.001, 1.034]); this is not a registered efficiency result. Since opponent racks are not logged, equal public state does not establish equal opponent hidden rack, and these counts do not isolate Macondo randomness from hidden draw differences.

The sole first Mitsake action divergence was diagnostically clear: seed 20298075, turn 24, bag empty, score 314–387, and rack `AEORS`. Control chose `8L RASE 23`; treatment chose `8K AROSE 26`, which empties the rack. For the same candidate root placement, logged mean utility changed from 12 to 36, matching the rule-based terminal spread adjustment `play score + 2 × opponent rack face value`. This is a real-position mechanism check, not evidence that the change improves match strength. Reproduce the audit with `python mitsake/scripts/m946_trajectory_audit.py --experiment ai-vault-scrabble/AI_Vault/experiments/M-946 --output ai-vault-scrabble/AI_Vault/experiments/M-946/trajectory_audit.json`.
