# SPACE-G01 equal-score placements outside the six: fixed local screen (prediction gate failed, closed)

**Tree node:** SPACE-G01 (parent G01); local development only; default-off;
no Macondo panel, official seeds, promotion, or strength claim in this node.
**Two-reply mobility MAE did not improve >=5% versus the raw mobility-count
comparator, so the policy screen was not run; route closed without
integration.**

Mechanistic estimator (as frozen): existing default-off G01 selector
(`native_g01_geometry_alternative`, same score/spend, 32 common opponent
racks, shrink z=0.25) over all placements including outside the frozen
top-six, with inside/outside-six switch classification. Transfer target was
actor legal move count after two opponent replies.

Transfer (40 fresh static games `1327450001-1327450040`, 120 snapshots):
mechanistic MAE **1075.8993** / MSE **3025401.27** vs raw-count MAE
**1074.7083** / MSE **3939614.98**; MAE reduction **-0.11%** (gate >=5% FAIL);
transfer F **1.3022** PASS by MSE.

No roots were evaluated, no outside-six contribution was measured, no panel
was run, and no integration, parity/clock claim, official seeds, or default
change followed. The incumbent champion-incumbent CI gate from the original
G01 panel remains unmet by the earlier G01 panel result itself
(delta MP -0.003125); this branch adds no new evidence for it.

Evidence: `SPACEG01_OUTSIDE_PREREG_2026-12-28.md`,
`SPACEG01_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/spaceg01_outside.py`.
