# M1135 actor-selected KLV leaves vs common static alternatives

**Finding: Quackle selected substantially higher-valued KLV leaves than Mitsake in early/mid/late play, while diverging more from the common static-equity top move.** Analyzed 1,879 legal play decisions from M1126 depth2 traces (943 Mitsake, 936 Quackle); 9 Mitsake and 31 Quackle exchange/pass turns were excluded from play-leave calculations. Local NWL23 KLV2 was used for both actors; recorded scores matched regenerated legal moves on every decision.

| Actor | Mean selected leave | Mean best static-equity leave | Selected move static top | Mean static-equity regret |
|---|---:|---:|---:|---:|
| Mitsake | 1.679 | 2.898 | 81.8% | 0.757 |
| Quackle Toronto | 3.097 | 3.425 | 37.9% | 4.660 |

Quackle's selected leaves were 2.14 early, 5.51 middle, and 5.54 late, versus Mitsake's 1.33, 1.86, and 0.99. Quackle's bag<7 leaves averaged 0.42 versus Mitsake's 2.69, consistent with a different endgame regime. Quackle also exchanged/passed more often (31 vs 9 turns). Raw selected bingo rates were 17.9% vs 16.9%.

The shared KLV2 score+leave comparator is not Quackle's own evaluation and is not an oracle; the high Quackle static regret cannot be read as a Quackle error. The data does support a concrete rack-retention difference that could plausibly contribute to Quackle's higher bingoable-rack frequency. Next: screen a fixed, modest root-leave bonus on fresh outcome-blind development views, with held-out corrected-rollout utility and no strength claim.

Runtime: 236.82 s. KLV2 path/hash in results JSON. No engine source/defaults or seeds changed.

Artifacts: `M1135_actor_leave_alternatives_diagnostic.py`, `M1135_actor_leave_alternatives_progress.jsonl`, and `M1135_actor_leave_alternatives_results.json`.
