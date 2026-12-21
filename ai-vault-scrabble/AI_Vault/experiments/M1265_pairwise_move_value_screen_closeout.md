# M1265 closeout: pairwise move-value model screen

The frozen split used 20 training and 20 held-out M1126 source clusters. All
six-root training values, held-out baseline choices, and 32 held-out reference
worlds per position completed; every selected action was legal and all 40
source trace hashes matched.

On the 20 held-out positions, model-minus-native-6x4 reference value averaged
**+0.668 points/decision**, with source-cluster bootstrap 95% CI
**[-0.757, +2.645]**. Feature construction plus inference p95 was **2.80 ms**,
above the preregistered 1 ms limit. Both advance gates failed. Do not integrate
this fitted model or claim a strength gain.

This is a small development screen against an imperfect native depth-2
teacher. The positive point estimate is too uncertain to distinguish useful
ranking signal from position variance, and the CPU gate failed. No tuning or
cohort expansion was made after observing the result.

Preregistration: `M1265_pairwise_move_value_screen_preregistration.md`.
Frozen contexts: `M1265_pairwise_move_value_freeze.json`.
Result: `M1265_pairwise_move_value_screen.json`.
Runner: `../../../mitsake/scripts/m1265_pairwise_move_value_screen.py`.
Seeds: 126501021 / 126501121 / 126501221 / 126501321. No game outcomes,
official seeds, or champion defaults were used.
