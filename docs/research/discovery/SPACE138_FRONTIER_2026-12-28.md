# SPACE-138 forced short-play phase anticipation: local screen (gate failed, closed)

**Tree node:** SPACE-138 (parent A138); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Transfer timing
gates passed strongly, but policy spread failed versus static control and its
paired CI gate failed; route closed without integration.**

Mechanistic estimator: recent frontier-per-tile over the last six scoring
plays (threshold validity-calibrated to <=1.25 before policy outcomes; scan
median 1.375, original 0.5 yielded zero states); timing T is when two
consecutive own plays spending <=2 first complete (censored 4). Candidate
value `static_equity(a) + 3.0 * E[T(a)]` over 12 selection worlds.
Occupied-fraction comparator replaces T by `4 - 3*occupied_fraction`.

Transfer (40 fresh static games `1321255001-1321255040`, 72 snapshots):
mechanistic MAE **0.1782** / MSE **0.1217** vs occupied-fraction MAE **0.6302**
/ MSE **0.4301**; MAE reduction **71.72%** (gate >=10% PASS); F **3.5335**
PASS.

Holdout: 60 fresh roots `1321250001-1321251200` (observed valid seed range
`1321250001-1321250082`; first turn at bag>=20 with frontier ratio <=1.25,
mean ratio 1.1230), 12 selection worlds/root `1321256001-1321256720`, 16
evaluation worlds/root `1321260001-1321260960`, native seeds
`1321270001-1321270060`.

- Timing T: candidate **3.8594**, static control **3.8625**, comparator
  **3.8646**, native **3.8729** (near-censored for all selectors; short-phase
  rates candidate 0.0531 vs control 0.0521).
- Eval spread: candidate **+1.3740**, static control **+1.6302** (FAIL
  >control), comparator **+1.8438**, native **-0.5760** (point PASS).
  Candidate − native **+1.9500**, CI **[-2.3283,+6.2969]** (lower>0 FAIL).
  MP candidate 0.5135 vs control 0.5151 vs native 0.5130.
- Switches vs control 4/60, vs comparator 4/60, vs native 27/60; leave bands
  roots low/mid/high = 11/39/10; all 60 roots complete; select mean 4.97 s /
  max 10.28 s (8 workers); no integration, parity/clock claim, or default
  change.

Evidence: `SPACE138_FRONTIER_PREREG_2026-12-28.md`,
`SPACE138_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/space138_frontier.py`.
