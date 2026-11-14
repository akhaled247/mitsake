# M550 paired inference deadline results

**Classification:** within-state compute mechanism diagnostic on nine opened states; not confirmation or strength evidence.

## Result

All nine 6s treatment histories passed exact parity, inference ran in all nine calls, and no process timed out. The treatment completed more mini-sims in 9/9 states (median increase 4). The preregistered paired LiftBits gate **failed**: LiftBits increased in only 5/9 states, below the required 7/9.

| Fixture | LiftBits 3s | LiftBits 6s | Paired delta | Mini-sims 3s?6s | Wall 6s |
|---|---:|---:|---:|---:|---:|
| seed20269718_game0 | +1.367 | +2.452 | +1.085 | 5?8 | 6.13s |
| seed20269719_game1 | +0.611 | +0.300 | -0.311 | 6?10 | 6.05s |
| seed20269720_game2 | +0.294 | +0.629 | +0.335 | 3?6 | 6.75s |
| seed20269721_game3 | -0.023 | +0.378 | +0.402 | 2?5 | 7.74s |
| seed20269722_game4 | -0.831 | +0.339 | +1.171 | 5?10 | 6.21s |
| seed20269723_game5 | -0.986 | -1.346 | -0.361 | 3?5 | 7.80s |
| seed20269724_game6 | -0.115 | +0.040 | +0.155 | 5?9 | 6.33s |
| seed20269725_game7 | +0.748 | +0.634 | -0.114 | 5?10 | 6.06s |
| seed20269726_game8 | +0.090 | +0.087 | -0.003 | 5?9 | 6.28s |

The count of positive LiftBits rose from 5/9 at 3s to 8/9 at 6s, but extra inference did not improve every state's true-leave probability; median paired change was +0.155 bits. All 6s parent contexts expired, and process wall ranged 6.05-7.80s. More inference work increased sample count but produced mixed posterior changes. This does not support a uniform ?more compute improves posterior? rule.

The first runner failed before reading fixtures because its cloned input path was wrong; it made zero calls. Retry1 corrected only the path, and all nine registered calls completed. Both freezes and artifacts are retained. No strength, move-quality, or production-default inference follows.
