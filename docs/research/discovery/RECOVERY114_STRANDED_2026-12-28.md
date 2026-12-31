# RECOVERY-114 expensive-tile carrying-cost pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-114 (parent A114); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Stranded reduction, transfer, and sale-proceeds gates passed, but the
static-penalty comparator stranded much less and spread/MP gates failed;
route closed without integration.**

Mechanistic estimator: expensive tiles J/X/Q/Z (>=8 face); candidate value
`static_equity(a) - 0.30 * E[stranded_face_turns]` over the next three own
turns in common public worlds; static-penalty comparator
`static_equity(a) - 0.90 * kept_expensive_face(a)`. Root band was extended to
`1379834001-1379839999` before any policy outcome (initial 1,200 seeds yielded
only 42 valid roots); selection/evaluation/native bands unchanged.

Transfer (40 fresh static games `1379870001-1379870040`, 114 snapshots):
mechanistic MSE **30.5677** / MAE **4.3070** vs static-persistence MSE
**233.9649** / MAE **13.6491**; F **7.6540** → PASS >1.

Holdout: 60 fresh roots in `1379834001-1379839999` (observed valid seed range
`1379834062-1379835582`; prefixes `(3,5,7,9,11,13)`, bag>=20, initial
expensive tile with kept-face variation >=8), 12 selection worlds/root
`1379840001-1379840720`, 16 evaluation worlds/root `1379850001-1379850960`,
native seeds `1379860001-1379860060`.

- Stranded face-turns: candidate **8.0208**, static control **12.6208**
  (reduction **36.45%**, gate >=10% PASS); static-penalty **5.4771**
  (candidate > penalty FAIL); native **12.4521**.
- Sale proceeds (root + next three own turns): candidate **12.2833** vs
  control **12.0208** (not lower PASS); root sale candidate 6.9333 vs control
  3.8333; forced-dump face 0.0 for every selector.
- Eval spread: candidate **+1.0865**, static control **+1.8813** (FAIL),
  static-penalty **-4.3698**, native **+1.8177** (FAIL). Candidate − native
  **-0.7313**, CI **[-4.7261,+3.1709]** (FAIL). MP candidate 0.4969 vs control
  0.5005 (FAIL) vs native 0.5021.
- Switches vs control 19/60, vs penalty 14/60, vs native 27/60; leave bands
  roots low/mid/high = 28/24/8; all 60 roots complete; select mean 4.99 s /
  max 11.21 s (8 workers); no integration, parity/clock claim, or default
  change.

Evidence: `RECOVERY114_STRANDED_PREREG_2026-12-28.md`,
`RECOVERY114_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery114_stranded.py`.
