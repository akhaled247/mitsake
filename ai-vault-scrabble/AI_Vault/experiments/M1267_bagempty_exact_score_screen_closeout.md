# M1267 closeout: bag-empty exact-score decisions

All 40 frozen M1126 control positions from 34 source clusters completed the
registered baseline and two bounded native exact-score calls. Exact root
proofs completed in **7/40** states; current-action continuation proofs
completed in **32/40**, leaving **7 paired exact states**. Every solver call
respected the 1,980 ms native budget; no source hash changed.

In the seven paired states, the exact root action differed from the current
6x4 action four times. Mean exact-spread advantage was **+7.29 points** for
the exact root action. However, both actions had the same exact win/draw/loss
category in all seven states (five wins, two losses); there were **zero
confirmed W/D/L misses**. The preregistered follow-up gate required at least
three category misses and eight paired states, so it failed.

The full-spread solver is too often censored at this budget to support a
threshold extension from this cohort. The small paired sample shows no
category errors and cannot establish that +7.29 spread difference generalizes.
Do not change exact threshold or defaults. Next, fix depth-1 native-call
telemetry exposed by the clock audit; this is instrumentation only and will
enable trustworthy stage profiling.

Preregistration: `M1267_bagempty_exact_score_screen_preregistration.md`.
Frozen states: `M1267_bagempty_exact_score_freeze.json`.
Result and durable progress: `M1267_bagempty_exact_score_screen.json`,
`M1267_bagempty_exact_score_progress.jsonl`.
Runner: `../../../mitsake/scripts/m1267_bagempty_exact_score_screen.py`.
No game outcomes, match seeds, or champion changes were used.
