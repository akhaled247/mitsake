# CONVERT-141 bingo surplus relative to replaced play: local screen (passed, closed)

**Tree node:** CONVERT-141 (parent A141); local development only; default-off;
no official seeds, promotion, defaults, Macondo panel, or strength claim.
**All frozen local gates passed.** Engine integration is deferred (see below);
no champion default was changed.

Mechanistic estimator: D at an actor turn is best bingo `(score+KLV leave)`
minus best ordinary `<7`-tile `(score+KLV leave)`. Candidate value
`static_equity(a) + E[D_next(a)]` over 12 selection worlds (next-turn D after
the reply, 0 when undefined). Fixed-bonus comparator credits +50 per
accessible next-turn bingo.

Transfer (120 fresh static games `1325115001-1325115120`, 64 snapshots whose
next own turn has both bingo and ordinary plays): mechanistic MAE **15.1608**
/ MSE **436.0131** vs fixed-bonus MAE **19.3323** / MSE **573.1407**; MAE
reduction **21.58%** (gate >=5% PASS); F **1.3145** PASS.

Holdout: 60 fresh roots `1325110001-1325111200` (observed valid seed range
`1325110005-1325110532`; prefixes `(3,5,7,9,11,13)`, bag>=20, eligible kept
sizes spanning <=4 and >=5), 12 selection worlds/root
`1325116001-1325116720`, 16 evaluation worlds/root `1325120001-1325120960`,
native seeds `1325130001-1325130060`.

- Eval spread: candidate **-28.6365**, static control **-29.4885** (PASS),
  fixed-bonus comparator **-29.0438**, native **-35.4646** (PASS).
  Candidate − native **+6.8281**, CI **[+1.9406,+12.0979]** (lower>0 PASS).
  Candidate − control **+0.8521**. MP candidate 0.3865 vs control 0.3818 vs
  native 0.3661.
- Next-turn D: candidate **10.0765** vs control **10.0651** vs comparator
  **10.1334** vs native **8.4357**; bingo access rates candidate 0.3125 vs
  control 0.3115. Selection D means candidate 11.6741 vs control 10.8174.
- Switches vs control 10/60, vs comparator 1/60, vs native 27/60; leave bands
  roots low/mid/high = 9/45/6; all 60 roots complete; offline select mean
  100.6 s / max 721.5 s per root (8 workers; screening selector only).

Integration note: the screening selector enumerates all legal plays and KLV
leaves per world in Python (~100 s/root), far above any decision clock, so no
default-off SearchAgent option was wired in this node. A native implementation
plus parity/clock tests and a separate panel would be required before any
opt-in claim; the frozen gates above are local-screen evidence only.

Evidence: `CONVERT141_BINGO_PREREG_2026-12-28.md`,
`CONVERT141_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/convert141_bingo.py`.
