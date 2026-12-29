# TEMPO-122 scoring-turn differential pace pricing: local screen (prediction gate failed, closed)

**Tree node:** TEMPO-122 (parent A122); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Mechanistic
turn-gap MAE was worse than the mean-consumption comparator, so the policy
stage was not run; route closed without integration.**

Mechanistic estimator: per-seat empirical joint `(tiles_used, scoring,
is_exchange)` history categories (+0.5 smoothing), alternating pace
simulations through settlement (rack/bag depletion, go-out or six-zero rule)
counting scoring-turn differential. Comparator: deterministic mode-category
trajectory per seat.

Transfer (40 fresh static games `1368355001-1368355040`, 120 snapshots at
bag 10–30): mechanistic MAE **0.5253** / MSE **0.3152** vs mean-consumption
MAE **0.4083** / MSE **0.4083**; MAE reduction **-28.64%** (gate >=5% FAIL);
transfer F (MSE ratio) **1.2956** PASS. The fractional simulation means lose
on MAE to the integer mode trajectory even while winning on MSE.

No roots were evaluated, no switches/timing claimed, and no integration,
parity/clock claim, official seeds, or default change followed.

Evidence: `TEMPO122_TURNGAP_PREREG_2026-12-28.md`,
`TEMPO122_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/tempo122_turngap.py`.
