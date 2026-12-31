# RECOVERY-116 held-blank exercise timing: local screen (gate failed, closed)

**Tree node:** RECOVERY-116 (parent A116); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer passed, but realized blank-surplus gain was negative and
blank-free/MP/paired-CI gates failed; route closed without integration.**

Mechanistic estimator: blank surplus per actor turn is play score minus best
blank-preserving score when a blank is exercised (`-20` per blank exchanged),
plus `+10` per blank still held at horizon end. Candidate value
`static_equity(a) - 10*kept_blanks(a) + E[blank_surplus(a)]` over the root
plus next three own turns in common public worlds. Root band was extended to
`1377236001-1377246000` before any policy outcome (initial 3,000 seeds yielded
only 37 valid roots); selection/evaluation/native bands shifted within the
same gap, transfer/bootstrap unchanged.

Transfer (40 fresh static games `1377270001-1377270040`, 70 snapshots):
mechanistic MSE **384.6089** / MAE **13.3643** vs timeless-held MSE
**1923.8714** / MAE **38.3286**; F **5.0021** → PASS >1.

Holdout: 60 fresh roots in `1377236001-1377246000` (observed valid seed range
`1377236337-1377241161`; prefixes `(3,5,7,9,11,13)`, bag>=20, blank held with
blank-using and blank-preserving eligible alternatives), 12 selection
worlds/root `1377247001-1377247720`, 16 evaluation worlds/root
`1377249001-1377249960`, native seeds `1377251001-1377251060`.

- Blank surplus: candidate **49.1542**, static control **49.3469** (gain
  **-0.1927**, gate >=+1.0 FAIL); native **45.0396**.
- Eval spread: candidate **-4.3594**, static control **-4.6792** (point PASS),
  native **-5.4688** (point PASS). Candidate − native **+1.1094**, CI
  **[-1.6250,+3.7531]** (lower>0 FAIL).
- Blank-free future turns: candidate **1.1792** vs control **1.1813** (FAIL
  at-least-control); native 1.2906. MP candidate 0.4719 vs control 0.4740
  (FAIL not-lower) vs native 0.4708.
- Switches vs control 11/60, vs native 23/60; leave bands roots low/mid/high
  = 0/19/41; all 60 roots complete; select mean 11.42 s / max 36.64 s
  (8 workers); no integration, parity/clock claim, or default change.

Evidence: `RECOVERY116_BLANK_PREREG_2026-12-28.md`,
`RECOVERY116_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery116_blank.py`.
