# RECOVERY-120 stem pivot lower-quartile pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-120 (parent A120); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer passed and spread points improved, but lower-quartile gain was
only +1.42 points (<+2.0 gate) and the paired CI gate failed; route closed
without integration.**

Mechanistic estimator: equal-size keeps trigger on one-draw completion
probability span (exact refill expectation, best play >=25; swap probe for
full racks); candidate value `static_equity(a) + Q1_next2_points(a)` over
12 selection worlds (25th percentile, bad-draw pivot value).

Transfer (40 fresh static games `1318755001-1318755040`, 120 snapshots):
mechanistic MSE **1381.2376** / MAE **29.0243** vs raw-count MSE **2455.1165** /
MAE **38.3611**; F **1.7775** → PASS >1.

Holdout: 60 fresh roots `1318743001-1318744200` (observed valid seed range
`1318743007-1318743548`; prefixes `(3,5,7,9,11,13)`, bag>=20), 12 selection
worlds/root `1318750001-1318750720`, 16 evaluation worlds/root
`1318760001-1318760960`, native seeds `1318770001-1318770060`.

- Lower-quartile next-two-turn points (25th percentile across roots):
  candidate **71.4063**, static control **69.9844** (gain **+1.4219**, gate
  >=+2.0 FAIL); native **68.3438**. Mean next-two points candidate 80.9635 vs
  control 83.2667 vs native 78.6240. Selection Q1 means candidate 69.8375 vs
  control 64.1542 did not fully transfer.
- Eval spread: candidate **-16.5198**, static control **-18.3625** (PASS),
  native **-18.9438** (PASS). Candidate − native **+2.4240**, CI
  **[-2.2866,+7.1615]** (lower>0 FAIL). MP candidate 0.4583 vs control 0.4302
  vs native 0.4411.
- Completion probability candidate mean 0.4351 vs control 0.5140; switches vs
  control 26/60, vs native 40/60; leave bands roots low/mid/high = 8/50/2; all
  60 roots complete; select mean 4.57 s / max 11.49 s (8 workers); no
  integration, parity/clock claim, or default change.

Evidence: `RECOVERY120_PIVOT_PREREG_2026-12-28.md`,
`RECOVERY120_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery120_pivot.py`.
