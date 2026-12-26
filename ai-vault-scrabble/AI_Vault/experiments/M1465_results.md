# M1465 results - trial-budget 6x16 screen vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 20 fresh clusters (40 games per arm).
Control W-D-L 17-1-22; candidate W-D-L 16-0-24.
Paired candidate-minus-control match points -0.0375 (95% cluster CI [-0.2375, 0.1625]); mean spread delta 8.250 ([-17.675, 35.875]).
Mean game-total SearchAgent time control/candidate 1019.2/3769.5 ms; Macondo 17441.2/17757.0 ms.
Clock maxima/search-over-2000: control 1082.406ms/0, candidate 1934.239ms/0.
Action differences: {"different_game_move_sequences": 38, "first_divergence_actor_counts": {"macondo-zig-auto": 4, "search": 34}, "games_with_search_action_difference": 38, "identical_game_move_sequences": 2}.
Registered screen gate (delta MP >= +0.02 and spread delta > 0): False. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1465_summary.json`, preregistration, and source freeze.

## Result and disposition

**CLOSED / SCREEN GATE FAILED / NO ADVANCE.** Control W-D-L **17-1-22**;
candidate 6x16 W-D-L **16-0-24**. Paired candidate-minus-control match points
**-0.0375** (95% cluster bootstrap CI **[-0.2375, +0.1625]**); mean paired
spread delta **+8.250** (95% CI **[-17.675, +35.875]**). The preregistered
screen gate required both paired MP delta >= +0.02 and spread delta > 0;
delta MP failed. No adoption, default change, or retuning on these seeds.

Mean game-total SearchAgent time was 1,019.2 ms control vs 3,769.5 ms
candidate; Macondo 17,441.2 vs 17,757.0 ms. Max SearchAgent decision was
1,082.406 ms control vs 1,934.239 ms candidate (zero >2,000/2,050/2,100 ms);
Macondo max was 2,010.202 vs 2,003.090 ms (zero >2,050/2,100 ms). Both 40-game
arms passed independent outcome-excluding legality, deal-parity, config
(trials 4 vs 16, legacy rollout utility, max_score reply, KLV2, defaults) and
clock audits; source freeze verified. Action-different game sequences 38/40;
first divergence Search 34 / Macondo 4.

The 6x16 trial-budget route is closed on these seeds; the postmortem's
4-trial instability finding remains a descriptive diagnostic only and does not
establish a strength gain from uniform trial scaling.

## Seed/protocol record

Main seeds `20304083-20304102` are **CONSUMED**. Smoke and pre-main protocol
amendments: invalid initial smoke seed `20304103` (`--siu-model` typo) retired;
smoke `20304104` (audit metadata expectation mismatch) retired; valid smoke
`20304105` audits passed and retired. See
`M1465_trial_budget_protocol_amendment_01.md` and
`M1465_trial_budget_protocol_amendment_02.md`; superseded freezes preserved as
`M1465_source_freeze_pre_amendment01.json` and
`M1465_source_freeze_pre_amendment02.json`.
