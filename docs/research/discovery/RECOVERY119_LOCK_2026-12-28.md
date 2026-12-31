# RECOVERY-119 competitive-intersection lock pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-119 (parent A119); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer passed and spread points improved, but forced retention did not
reduce (slightly increased) and the paired CI gate failed; route closed
without integration.**

Mechanistic estimator: lock set = intersection of retained multisets across
competitive plays (static equity within 5.0 of best), nonblank letters only;
candidate value `static_equity(a) - 3.0 * E[forced_retained_turns]` over the
next two own turns in common public worlds.

Transfer (40 fresh static games `1311805001-1311805040`, 120 snapshots):
mechanistic MSE **0.2421** / MAE **0.4528** vs single-tile-frequency MSE
**1.1082** / MAE **0.9143**; F **4.5767** → PASS >1.

Holdout: 60 fresh roots `1311795001-1311796200` (observed valid seed range
`1311795002-1311795796`; prefixes `(3,5,7,9,11,13)`, bag>=20, nonempty lock
with spender/retainer eligible plays; mean lock size 1.8167), 12 selection
worlds/root `1311800001-1311800720`, 16 evaluation worlds/root
`1311810001-1311810960`, native seeds `1311820001-1311820060`.

- Forced-retained turns (next two own turns): candidate **0.9146**, static
  control **0.9104** (reduction **-0.46%**, gate >=10% FAIL); native
  **0.9615**. Selection-world means were candidate 0.8694 vs control 0.8986,
  which did not transfer to evaluation worlds.
- Eval spread: candidate **-10.3302**, static control **-11.5219** (PASS),
  native **-12.5552** (PASS). Candidate − native **+2.2250**, CI
  **[-2.1604,+6.8260]** (lower>0 FAIL). MP candidate 0.4646 vs control
  0.4594 vs native 0.4630.
- Switches vs control 5/60, vs native 27/60; leave bands roots low/mid/high
  = 7/49/4; all 60 roots complete; select mean 5.65 s / max 13.36 s
  (8 workers); no integration, parity/clock claim, or default change.

Evidence: `RECOVERY119_LOCK_PREREG_2026-12-28.md`,
`RECOVERY119_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery119_lock.py`.
