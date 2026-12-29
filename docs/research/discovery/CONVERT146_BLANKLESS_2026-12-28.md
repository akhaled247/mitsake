# CONVERT-146 natural-only bingo conversion pricing: local screen (gate failed, closed)

**Tree node:** CONVERT-146 (parent A146); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Transfer passed
narrowly and unconditional conversions rose, but spread gates failed and the
pooled conditional denominator was degenerate for control/comparator; route
closed without integration.**

Mechanistic estimator: natural (blankless) conversion probability over the
actor's next two own turns conditional on a no-blank next rack, priced as
`static_equity(a) + 20 * P_natural_convert(a)` in 12 common public worlds.
The undifferentiated comparator credits any next-two-turn bingo access
instead. The root band was extended to `1382981001-1382985000` before any
policy outcome because the original band yielded only 37 valid roots.

Transfer (120 fresh static games `1382985001-1382985120`, 227 snapshots):
mechanistic Brier **0.15299** vs frozen binary-access Brier **0.16032**;
F **1.0479** → PASS >1 (narrow).

Holdout: 60 fresh roots (observed valid seed range
`1382981012-1382982825`; first bag>=20 rack-7 turn with a legal bingo and
wildcard dependence differing across eligible keeps), 12 selection
worlds/root `1382986001-1382986720`, 16 evaluation worlds/root
`1382990001-1382990960`, native seeds `1383000001-1383000060`.

- Unconditional blankless conversion: candidate **0.1375** vs static control
  **0.05729** (not-lower gate PASS), comparator **0.05729**, native **0.08854**.
  Any-bingo access candidate 0.5542 vs control 0.8219.
- Pooled conditional natural conversion: candidate **0.23077** (105/455
  no-blank-next-rack worlds) vs native **0.22165** (43/194); control and
  comparator had **0** such worlds (their kept blank remained in every next
  rack), so the +10% conditional-gain gate is coded FAIL and is degenerate
  rather than a measured 0% rate.
- Eval spread: candidate **+41.9458**, static control **+45.9240** (FAIL),
  comparator **+44.3333**, native **+42.6156** (FAIL). Candidate − native
  **-0.6698**, CI **[-5.6845,+4.3073]** (lower>0 FAIL). Candidate − control
  **-3.9781**. MP candidate 0.6750 vs control 0.7026 vs native 0.6859.
- Switches vs control 30/60, vs comparator 31/60, vs native 36/60; leave
  bands roots low/mid/high = 0/1/59; all 60 roots complete; select mean
  5.32 s / max 13.03 s (8 workers); no integration, parity/clock claim, or
  default change.

Evidence: `CONVERT146_BLANKLESS_PREREG_2026-12-28.md`,
`CONVERT146_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/convert146_blankless.py`.
