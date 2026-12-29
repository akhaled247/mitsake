# RECOVERY-118 short-exit survival pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-118 (parent A118); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**The no-exit metric was degenerate after refill (zero no-exit turns for every
selector), the candidate never switched from control, and forced/spread/CI
gates failed; route closed without integration.**

Mechanistic estimator: short exits are legal 2–3 tile plays; candidate value
`static_equity(a) - 3.0 * E[no_exit_turns]` over the next three own turns in
common public worlds. Trigger required eligible kept racks (against the root
board) to span zero vs >=1 short exits.

Transfer (40 fresh static games `1347020001-1347020040`, 120 snapshots):
mechanistic MSE **0.1186** / MAE **0.1882** vs expected-count MSE **0.2000** /
MAE **0.1833**; F **1.6867** → PASS >1 by MSE.

Holdout: 60 fresh roots `1346984001-1346985200` (observed valid seed range
`1346984006-1346984665`; prefixes `(3,5,7,9,11,13)`, bag>=20), 12 selection
worlds/root `1346990001-1346990720`, 16 evaluation worlds/root
`1347000001-1347000960`, native seeds `1347010001-1347010060`.

- Forced sub-15 disposals: candidate **0.1583**, static control **0.1583**
  (reduction **0%**, gate >=10% FAIL); native **0.1740**.
- No-exit turns: **0.0 for candidate, control, and native**; mean short-exit
  count per turn candidate/control **681.75**, native 604.05. Root short
  count mean 405.57, shared-tile share mean 0.6678. Selection no-exit means
  were 0.0 for both candidate and control, so candidate = control on all 60
  roots (switches vs control **0/60**, vs native 24/60).
- Eval spread: candidate **-13.7688** = static control (FAIL >control),
  native **-17.6188**. Candidate − native **+3.8500**, CI
  **[-0.5136,+8.4230]** (lower>0 FAIL). MP candidate/control 0.4411, native
  0.4057.
- Leave bands roots low/mid/high = 16/43/1; all 60 roots complete; select
  mean 8.37 s / max 18.84 s (8 workers); no integration, parity/clock claim,
  or default change.

Diagnosis: after refill on a developed board there are hundreds of legal
2–3 tile plays, so "no short exit" never occurs and cannot price the shared-
tile fragility that the root trigger measures on kept racks. A useful
successor would need a scoring/shortlist threshold (e.g. exits scoring >=15)
rather than existence of any short play.

Evidence: `RECOVERY118_SHORTEXIT_PREREG_2026-12-28.md`,
`RECOVERY118_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery118_shortexit.py`.
