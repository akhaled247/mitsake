# TEMPO-128 depleted-pool marginal draw pricing: local screen (gate failed, closed)

**Tree node:** TEMPO-128 (parent A128); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Depleted regret
and transfer gates passed, but the paired spread CI gate failed; route closed
without integration.**

Mechanistic estimator: marginal quality = leave-value increments of draws
3–6 (bag pop order) added to kept rack; candidate value
`static_equity(a) + E[marginal_quality(a)]` over 12 selection worlds at
depleted-pool roots (duplicated low-utility share >=0.10, validity-calibrated
from 0.35 before policy outcomes; scan median 0.061, q90 0.136).
Constant-turnover comparator credits +1 per draw beyond the second.

Transfer (40 fresh static games `1378415001-1378415040`, 32 snapshots):
mechanistic MSE **89.6050** / MAE **7.2701** vs constant MSE **120.1644** /
MAE **7.4123**; F **1.3410** → PASS >1.

Holdout: 60 fresh roots `1378409001-1378410200` (observed valid seed range
`1378409009-1378409394`; first turn at bag 15–40 with share>=0.10, mean bag
32.0, mean share 0.1399), 12 selection worlds/root `1378416001-1378416720`,
16 evaluation worlds/root `1378420001-1378420960`, native seeds
`1378430001-1378430060`; all support actions evaluated for regret.

- Depleted-pool regret: candidate **14.2771**, constant **15.2042**
  (reduction **6.10%**, gate >=5% PASS); static control **14.8365** (PASS
  lower); native **14.8240**. Bag<=35 subset (40 roots): candidate 13.6953 vs
  control 13.8078 vs constant 13.5875 (descriptive reversal vs constant).
- Eval spread: candidate **-10.7458**, static control **-11.3052** (PASS),
  constant **-11.6729**, native **-11.2927** (point PASS). Candidate − native
  **+0.5469**, CI **[-3.3646,+4.4261]** (lower>0 FAIL). MP candidate 0.4568 vs
  control 0.4557 vs native 0.4500.
- Marginal quality candidate mean 4.5886 vs control -0.7866 vs constant
  -0.4580. Switches vs control 39/60, vs constant 41/60, vs native 35/60;
  leave bands roots low/mid/high = 6/48/6; all 60 roots complete; select mean
  7.89 s / max 17.16 s (8 workers); no integration, parity/clock claim, or
  default change.

Evidence: `TEMPO128_TURNOVER_PREREG_2026-12-28.md`,
`TEMPO128_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/tempo128_turnover.py`.
