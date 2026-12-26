# M1451 results: opponent-leave-aware depth-1 rollout utility

## Result

**Screen gate passed -> advance only to independent fresh-seed confirmation.
No champion-default change or adoption claim.**

Both 40-game arms across 20 fresh NWL23/WESPA seat-swapped clusters completed
and passed independent outcome-excluding legality, deal-parity, configuration,
KLV2, and 2,100 ms clock audits.

- Control W-D-L: **11-0-29**; Candidate W-D-L: **14-0-26**.
- Paired candidate-minus-control match points: **+0.075** (95% paired-cluster
  bootstrap CI **[-0.075, +0.225]**), 20,000 resamples seed 14510101.
- Mean paired spread delta: **+9.900** (95% CI **[-15.475, +34.825]**), seed
  14510102.
- Mean game-total SearchAgent time: control **970.6 ms**, candidate
  **1,329.8 ms**; Macondo: control **17,180.2 ms**, candidate **17,017.3 ms**.
- Max SearchAgent decision: control **1,990.534 ms**, candidate **1,987.607 ms**
  (zero >2,050 ms); max Macondo: control **2,001.190 ms**, candidate
  **2,004.067 ms** (zero >2,050 or >2,100 ms).
- Action differences: 34/40 game move sequences differed; first divergence
  actor was Search in 26 and Macondo in 8; 33/40 games had differing Search
  move sequences.

The preregistered screen gate (`delta_mp >= +0.02` and `delta_spread > 0` with
both audits passing) is true. The confidence intervals cross zero, so this is
a screen-only signal and cannot support a strength or adoption claim. A fresh
independent confirmation with new seeds is required before any default change.

**Evidence:** `M1451_summary.json`, `M1451_results.md`, both main arm
panels/progress/turns/audits, `M1451_source_freeze.json`,
`M1451_scoped_integrity_audit.json`, `M1451_protocol_amendment_01.md`,
`M1451_development_preflight.json`, preregistration, and
`mitsake/scripts/m1451_panel_tools.py`. Seeds 20303669-20303688 are `CONSUMED`;
smoke 20303689 is `INVOKED_RETIRED`; M1450 remains retired with no inference.
