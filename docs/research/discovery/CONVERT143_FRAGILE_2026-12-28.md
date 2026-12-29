# CONVERT-143 bingo-footprint fragility pricing: local screen (gate failed, closed)

**Tree node:** CONVERT-143 (parent A143); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Transfer Brier
passed, but policy spread failed versus native; route closed without
integration.**

Mechanistic estimator: fragile states have bingo footprints with a common
cell; candidate value `static_equity(a) + 20 * P_convert(a)` over 12 selection
worlds (conversion = static bingo on either of the next two own turns after
the reply). Independence comparator credits `1-(1-0.25)^n_next` instead.

Transfer (120 fresh static games `1300205001-1300205120`, 133 fragile
snapshots): mechanistic Brier **0.19121** vs independence **0.23492**;
reduction **18.61%** (gate >=5% PASS); F **1.2286** PASS.

Holdout: 60 fresh roots `1300201001-1300204000` (observed valid seed range
`1300201009-1300201210`; first fragile turn per game, mean root footprints
39.65), 12 selection worlds/root `1300206001-1300206720`, 16 evaluation
worlds/root `1300210001-1300210960`, native seeds `1300220001-1300220060`.

- Conversion: candidate **0.3969**, static control **0.3948** (not lower
  PASS); comparator 0.3969; native **0.3708**. Next-turn footprint counts
  candidate 3.0375 vs control 2.9729.
- Eval spread: candidate **+50.2948**, static control **+50.0729** (PASS),
  comparator **+49.0031**, native **+51.6250** (FAIL >native). Candidate −
  native **-1.3302**, CI **[-6.1824,+3.4844]** (lower>0 FAIL). MP candidate
  0.7109 vs control 0.6943 vs native 0.7083 (descriptive point PASS).
- Switches vs control 19/60, vs comparator 18/60, vs native 36/60; leave bands
  roots low/mid/high = 0/26/34; all 60 roots complete; select mean 6.44 s /
  max 16.02 s (8 workers); no integration, parity/clock claim, or default
  change.

Evidence: `CONVERT143_FRAGILE_PREREG_2026-12-28.md`,
`CONVERT143_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/convert143_fragile.py`.
