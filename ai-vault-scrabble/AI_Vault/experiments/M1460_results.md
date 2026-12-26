# M1460 results: independent confirmation of opponent-leave rollout utility

**CLOSED / CONFIRMATION GATE FAILED / NO ADVANCE.** The M1451 positive screen
did not replicate on a larger independent fresh-seed cohort.

## Result

Both 120-game arms across 60 fresh NWL23/WESPA seat-swapped clusters completed
and passed independent outcome-excluding legality, deal-parity, configuration,
KLV2, and 2,100 ms clock audits. Source freeze verification passed before
outcome analysis (explicit source, compiled native module, KLV2, lexicon and
Macondo assets).

- Control W-D-L: **56-1-63**; Candidate W-D-L: **53-0-67**.
- Paired candidate-minus-control match points: **-0.02917** (95%
  cluster-bootstrap CI **[-0.09583, +0.03750]**), 20,000 resamples seed 14600101.
- Mean paired spread delta: **-11.850** (95% CI **[-26.842, +3.467]**), seed
  14600102.
- Mean game-total SearchAgent time: control **1,035.8 ms**, candidate
  **1,215.7 ms**; Macondo: control **17,895.2 ms**, candidate **17,177.3 ms**.
- Max SearchAgent decision: control **1,985.660 ms**, candidate **1,990.079 ms**
  (zero >2,000/2,050/2,100 ms); max Macondo: control **2,041.490 ms**, candidate
  **2,006.683 ms** (zero >2,050 or >2,100 ms).
- Action differences: 94/120 game move sequences differed; first divergence
  actor Search 55 / Macondo 39; 93/120 games had differing Search sequences.

The preregistered confirmation gate (both audits pass, delta MP >= +0.03, 95%
CI lower > 0, spread delta > 0) is **false**. No champion-default change, no
adoption, no retuning on these seeds. The opponent-leave utility remains
opt-in only and this confirmation route is closed on these seeds.

**Evidence:** `M1460_summary.json`, `M1460_results.md`, both main arm
panels/progress/turns/audits, source freeze, preregistration, and
`mitsake/scripts/m1460_panel_tools.py`. Seeds 20304001-20304060 are `CONSUMED`;
smoke 20304061 is `INVOKED_RETIRED`. A pre-invocation seed collision avoidance
(initial 20303717 append collided with concurrent M1454) is documented in the
preregistration; no moved seed was invoked or reused.
