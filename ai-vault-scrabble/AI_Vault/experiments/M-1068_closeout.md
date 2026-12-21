# M1068 closeout: score vs phase-conditioned win probability

**Disposition: no opt-in change.** Existing depth-2 `win_prob` activated on all six frozen close-score M1062 views, returned non-saturated root forecasts, and completed the same planned work as `spread` (96/99 trials, no fallbacks or cap hits). It chose the identical action in 6/6 positions. Thus paired terminal W/D difference was exactly zero.

The forecast was not uniformly calibrated under held-out Greedy continuations: across 384 independent hidden worlds there were 243 wins, 141 losses, no draws. Mean predicted decisive win probability was 0.653; binary Brier was 0.185 and mean absolute per-position calibration gap 0.111. Forecast vs observed decisive win rate: early loss .605 vs .438 (28/64); early control .739 vs .766 (49/64); mid loss .700 vs .547 (35/64); mid control .804 vs .953 (61/64); late loss .305 vs .234 (15/64); late control .762 vs .859 (55/64). The Wilson intervals are in the profile. These are outcome-stratified replay positions and Greedy is a weak continuation policy, so this is a calibration-limit diagnostic, not real-opponent validation. No draws occurred; tie handling remains untested.

No candidate changed the decision, so there is no supported W/D gain to implement or take into a fresh clocked match. `empirical_win_prob` remains closed by prior EX-275/276 and M1019 duplicate stop; this test used only existing `spread` and `win_prob`. M1038 and all seed dispositions are unchanged.

M1066 findings are persisted at `M-1066_closeout.md`. M1068 artifacts: `M-1068_close_score_winprob_freeze.json`, preregistration, actions, terminal progress/worlds, profile, integrity audit and source freeze.
