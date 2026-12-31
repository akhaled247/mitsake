# RECOVERY-112 joint duplicate clearance pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-112 (parent A112); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer prediction passed strongly, but retained-duplicate reduction was
only 2.28% (<10%) and spread gates failed; route closed without integration.**

Mechanistic estimator: duplicate excess excluding S/E/blank; candidate value
`static_equity(a) - 3.0 * E[retained_dup_turns]` over the next three own turns
in common public worlds (static replies/misses included, multiplicity-weighted
draws). Static-penalty comparator `static_equity(a) - 3.0 * kept_dup_excess`.

Transfer (40 fresh static games `1345900001-1345900040`, 120 snapshots):
mechanistic MSE **1.2227** / MAE **0.8743** vs static-penalty MSE **3.3083** /
MAE **1.3417**; transfer F **2.7057** → PASS >1.

Holdout: 60 fresh trigger roots `1345864001-1345864800` (observed valid seed
range `1345864007-1345864504`; prefixes `(3,5,7,9,11,13)`, bag>=20, initial
duplicate excess >=1, kept excess varies across eligible actions), 12
selection worlds/root `1345870001-1345870720`, 16 evaluation worlds/root
`1345880001-1345880960`, native seeds `1345890001-1345890060`.

- Retained duplicate-turns: candidate **1.9635**, static control **2.0094**
  (reduction **2.28%**, gate >=10% FAIL); static-penalty control **1.9708**
  (candidate <= penalty PASS); native **2.2594**. Duplicate-turn count
  candidate 1.5375 vs control 1.5646; joint events 0.6063 vs 0.6250;
  sequential events 0.9990 vs 1.0146.
- Eval spread: candidate **-29.6542**, static control **-29.6542** (equal;
  >control FAIL), static-penalty **-30.1552**, native **-29.6802**.
  Candidate − native **+0.0260**, CI **[-3.4333,+3.6438]** (lower>0 FAIL).
  MP candidate 0.3490 vs control 0.3500 vs native 0.3693.
- Switches vs control 7/60, vs penalty 8/60, vs native 22/60; leave bands
  roots low/mid/high = 14/41/5; all 60 roots complete; select mean 4.80 s /
  max 11.02 s (8 workers); no integration, parity/clock claim, or default
  change.

Evidence: `RECOVERY112_DUPCLEAR_PREREG_2026-12-28.md`,
`RECOVERY112_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery112_dupclear.py`.
