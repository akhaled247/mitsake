# M1062 closeout — equal-clock E4+S8 local verification

**Disposition: integrity passed; local W/D result is inconclusive; no default change.** The current native E4+S8 budget96 package completed 20 fresh seat-swapped NWL23 clusters (40 games) against the registered production champion, with identical **15,000 ms cumulative clock per side per game** and the frozen clock-forfeit rule.

| Measure | Result |
| --- | ---: |
| Candidate W/D/L | 22 / 0 / 18 |
| Candidate W/D score rate | **0.550** |
| 95% paired-cluster bootstrap CI | **[0.425, 0.675]** |
| Completed-game mean spread | +3.41 over 39 games |
| Clock forfeits | 1 candidate loss; 0.979 s beyond the remaining clock, then adjudicated immediately |
| Candidate / champion charged search wall | 290.628 s / 49.663 s |
| Whole-game wall | 340.546 s |
| Candidate depth-2 work | 43,456 full trials; 741 fallback trials; 31 cap-hit decisions |
| Candidate multi-root activation | 452/452 eligible decisions (100%); 477 candidate decisions total |

All 40 seed/seat rows are present. The 39 non-forfeit games terminated normally; one was awarded by the registered cumulative clock rule. All 948 applied actions passed `Game.apply`; the forfeit move was correctly left unapplied. The trace audit validated 949 pre-move public views, 15x15 boards, reconciliation of each combined unseen multiset with bag count plus opponent rack size, and zero hidden/future fields. Replay selection contains 54 costly candidate decisions from the 18 candidate-loss games (including the pre-forfeit action when relevant) and three ordinary controls from non-loss games.

The screen’s positive point estimate does not clear the primary uncertainty bar: its paired-cluster interval includes 0.5, and mean spread is modest. The candidate also consumed 5.85x the champion's measured decision wall within equal available game clocks. This is not enough evidence to call the package a competitive gain or trigger a serious-opponent match. Keep the package opt-in and frozen for any separately preregistered serious-opponent comparison; production champion defaults remain unchanged.

M1061's partial block **20301527-20301546** remains retired after its telemetry-overhead stop; its one game was excluded. M1062 used fresh seeds **20301547-20301566**, now consumed. No M1038 seeds were invoked or modified.

Evidence: preregistration, source freeze, synthetic pilot, 40-game `M-1062_progress.jsonl`, `M-1062_profile.json`, `M-1062_integrity_audit.json`, corrected `M-1062_replay_selection.json`, and frozen runner `mitsake/scripts/m1062_clocked_budget96_selfplay.py`. The runner-generated initial selection is preserved separately because its ordinary controls did not filter out candidate-loss games; corrected selection applies the unchanged preregistered non-loss rule, before any value analysis.
