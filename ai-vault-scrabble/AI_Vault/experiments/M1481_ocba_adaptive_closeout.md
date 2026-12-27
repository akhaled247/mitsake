# M1481 closeout: equal-work two-stage adaptive allocation failed

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1481 tested a T01/OCBA-style two-stage adaptive trial allocation at an equal
24-trial budget against fixed 6x4 on 48 fresh local NWL23/WESPA roots (192
paired static-equity terminal worlds). Adaptive allocation changed only
**3/48** actions (below the `>=8` gate); held-out 40-trial legacy reference
value delta was **-0.3558** (95% CI **[-0.8629, 0.0000]**). The paired terminal
proxy MP delta was +0.00521 (CI [0, +0.01563]) and spread -2.021
(CI [-7.240, +1.995]); adaptive decision wall mean/max 81.6/206.7 ms (clock
gate passed).

The activation, positive-reference and proxy-MP gates failed. This adaptive
allocation route is closed on this fresh cohort without retuning, official seed
reservation, engine/default change, or strength claim.

Artifacts: `M1481_ocba_adaptive_local_preregistration.md`,
`M1481_development_diagnostic.json`, and
`mitsake/scripts/m1481_ocba_adaptive_local_diagnostic.py`.
