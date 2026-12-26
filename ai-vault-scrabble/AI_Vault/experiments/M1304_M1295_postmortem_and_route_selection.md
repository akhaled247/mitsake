# M1304 M1295 postmortem and next-route selection

**Status: CLOSED / DESCRIPTIVE ONLY.** The M1295 control arm contains 40 complete current-Macondo games and player-public turn records. A Macondo move scoring at least 50 points occurred in every game (89 such moves total). Losses averaged 2.50 per game and wins 1.81; this threshold is only a high-score proxy, not a verified bingo count. The broad overlap and post-hoc outcome grouping do not isolate an actionable move error. No hidden-rack fingerprints or M1297 data were used.

The phase-substitution route is already answered by M1292. Its Macondo teacher activated 45 times in the bag-14-to-35 phase; both arms went 4-0-12, paired match-point delta was 0.000 (95% cluster CI [-0.3125,+0.3125]), and only 10/16 hybrid games met the registered activation threshold. Do not widen or retune that phase based on its outcome.

**Next investigation:** use the distinct direct terminal-outcome policy-optimization route from `LUNA_ENGINE_IDEAS_03.md` only after specifying a compact original parameterization with demonstrated decision activation. M1147 supplies a board-conditioned leave/bingo-opportunity signal; M1146's public opponent-bingo candidate did not transfer, so it must not be reused as a presumed win feature. First run a fresh development pilot testing whether a small policy perturbation changes SearchAgent decisions and yields consistent terminal W/D direction across independent worlds. Stop before fitting if signs or activation are weak. Keep M1295 seeds unusable for new matches and M1297 holdout quarantined.

**Limits:** this is a descriptive read of completed games, not a causal strength analysis. M1292 remains a hybrid-vs-Macondo screen, not stand-alone Mitsake evidence. No source/default change.

Evidence: `M1295_panel_control_turns.jsonl`, `M1295_panel_control_panel.json`, `M1292_phase_policy_substitution_closeout.md`, and prior M1146/M1147 artifacts.
