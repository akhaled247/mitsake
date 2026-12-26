# M1463 results: canonical unseen-ordering Macondo screen

**CLOSED / SCREEN GATE FAILED / NO ADVANCE.** The explicit canonical
unseen-ordering candidate did not improve match points on this fresh screen;
defaults remain unchanged and this canonical-order route is closed on these
seeds.

Both 40-game arms across 20 fresh NWL23/WESPA seat-swapped clusters completed
and passed independent outcome-excluding legality, deal-parity, configuration
(including `search_canonical_unseen_order`, wrapper patch module, champion
defaults/KLV2), and 2,100 ms clock audits. Source freeze verified.

- Control W-D-L: **20-0-20**; Candidate W-D-L: **19-0-21**.
- Paired candidate-minus-control match points: **-0.0250** (95% cluster
  bootstrap CI **[-0.2000, +0.1750]**), 20,000 resamples seed 14630101.
- Mean paired spread delta: **-10.575** (95% CI **[-43.725, +20.100]**), seed
  14630102.
- Mean game-total SearchAgent time: control **745.8 ms**, candidate **790.9 ms**;
  Macondo: control **17,265.2 ms**, candidate **16,990.1 ms**.
- Max SearchAgent decision: control **904.677 ms**, candidate **1,374.852 ms**;
  Macondo max: control **1,999.131 ms**, candidate **1,999.339 ms**; zero calls
  above 2,000/2,050/2,100 ms in either arm.
- Action differences: 39/40 game move sequences differed; first divergence
  actor Search 34 / Macondo 5; 39/40 games had differing Search move sequences.

The preregistered screen gate (`delta_mp >= +0.02` and `delta_spread > 0`)
failed. No adoption, default change, or retuning on these seeds. The M1461
public-state/integrity defect remains documented; canonical ordering was not
validated as a strength improvement here.

**Evidence:** `M1463_summary.json`, both main arm panels/progress/turns/audits,
`M1463_source_freeze.json`, `M1463_development_preflight.json`, preregistration,
and `mitsake/scripts/m1463_panel_tools.py` / `m1463_canonical_unseen_panel.py`.
Seeds 20304062-20304081 are `CONSUMED`; smoke 20304082 is `INVOKED_RETIRED`.
