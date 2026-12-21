# M1132 selected rack leaves vs static-equity alternatives

**Finding: depth-2 chose lower-valued rack leaves on average, but paired uncertainty includes zero.** Replayed 1,880 recorded Mitsake play decisions from the M1126 control and depth-2 arms. For each public position, all legal plays were regenerated and valued with the same local NWL23 KLV2 source. The comparison is descriptive: selected move versus the highest `score + KLV2 leave` legal move.

| Phase | Control selected leave | Depth-2 selected leave | Paired depth2-control delta (95% cluster bootstrap) | Mean static-equity regret, control / depth2 |
|---|---:|---:|---:|---:|
| Early | 2.377 | 1.335 | -1.012 [-2.295, +0.256] | 0.392 / 0.611 |
| Middle | 1.586 | 1.865 | +0.265 [-2.302, +3.073] | 0.333 / 0.504 |
| Late | 3.003 | 1.971 | -1.168 [-3.912, +1.632] | 0.882 / 1.140 |
| All | 2.384 | 1.679 | -0.735 [-2.039, +0.613] | 0.537 / 0.757 |

Depth-2 selected the static-equity top action on 81.8% of plays overall, versus 85.3% for control. The leaves it selected were on average 1.219 KLV points below the leave of its own static-equity top move (control: 0.999 below). These figures support investigating the depth-2 refill approximation; they do not show that static-equity regret caused weaker bingo opportunities or that restoring the static top move improves wins.

The M1126 depth-2 implementation intentionally defers our root refill until after the simulated opponent refill, as documented by EX-017. Actual `Game._play` refills the mover before handing over the turn. This approximation changes the bag available for the opponent's refill and can distort the sampled counter-rack. Next: prospectively register a corrected-turn-order rollout screen, changing only that draw order while keeping public information, move policy, and budgets fixed.

Runtime: 226.75 s. KLV2 path/hash recorded in the result JSON. No production source/defaults or seeds changed. Artifacts: `M1132_selected_leave_diagnostic.py` and `M1132_selected_leave_results.json`.
