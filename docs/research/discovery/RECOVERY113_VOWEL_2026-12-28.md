# RECOVERY-113 sustained vowel-shortage pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-113 (parent A113); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Transfer F passed on a tiny snapshot set, but the policy consecutive metric
did not reduce, forced turns never occurred, and spread gates failed; route
closed without integration.**

Mechanistic estimator: consonant-heavy trigger (initial vowels <=1,
consonants >=5, kept vowel counts spanning 0 and >=1); candidate value
`static_equity(a) - lambda * E[consecutive_vowel_free_low]` over the next
three own turns in common public worlds. Transfer games measured mean
forced-dump loss **4.6863** over 51 vowel-free turns, clipped to
`lambda = 5.0`.

Transfer (40 fresh static games `1313710001-1313710040`): only **12**
snapshots had a vowel-free current turn plus two future own turns.
Mechanistic MSE **0.0093** / MAE **0.0278** vs static-persistence MSE
**8.1667** / MAE **2.8333**; F **882.0** → PASS >1 (tiny-sample caveat).

Holdout: 60 fresh roots `1313670001-1313676000` (observed valid seed range
`1313670081-1313672791`; prefixes `(3,5,7,9,11,13)`, bag>=20; all 60 roots had
exactly one initial vowel; unseen vowel share mean 0.4479), 12 selection
worlds/root `1313680001-1313680720`, 16 evaluation worlds/root
`1313690001-1313690960`, native seeds `1313700001-1313700060`.

- Consecutive vowel-free low turns: candidate **0.00521**, static control
  **0.00521** (reduction **0%**, gate >=10% FAIL); static-penalty control
  **0.00104** (candidate > penalty FAIL); native **0.01354**. Low-turn counts
  candidate/control both 0.0125; vowel-free turns both 0.0531 (PASS not
  greater); forced vowel-free pass/exchange turns **0.0 for every selector**
  (fewer-than-control FAIL).
- Eval spread: candidate **-0.6542**, static control **-0.3521** (FAIL),
  static-penalty **+0.9198**, native **-0.6510**. Candidate − native
  **-0.0031**, CI **[-5.5292,+5.3636]** (FAIL). MP candidate 0.4766 vs control
  0.4797 vs native 0.4818.
- Switches vs control 1/60, vs penalty 8/60, vs native 25/60; leave bands
  roots low/mid/high = 12/40/8; all 60 roots complete; select mean 5.12 s /
  max 13.20 s (8 workers); no integration, parity/clock claim, or default
  change.

Evidence: `RECOVERY113_VOWEL_PREREG_2026-12-28.md`,
`RECOVERY113_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery113_vowel.py`.
