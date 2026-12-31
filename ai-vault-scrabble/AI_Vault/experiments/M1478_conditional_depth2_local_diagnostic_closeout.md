# M1478 closeout: conditional depth-2 proxy diagnostic failed

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1478 tested the M1383-style conditional depth-2 policy on a fresh independent
cohort of 100 public roots sampled by deterministic hash/max-flow from the
archived M1476 control-arm public turns (25 each in low-lead, low-trail,
mid-lead, mid-trail; no outcome fields read). Control was champion depth-1;
candidate used depth-2 6x4 spread with an 1,800 ms inner cap when bag <=14 or
the actor was trailing, otherwise depth-1. The two actions were evaluated on
four paired static-equity terminal worlds per root (400 paired worlds).

Results: 17/100 actions changed; conditional roots were 75/100. Mean paired
MP delta was **-0.0025** with root-cluster bootstrap 95% CI **[-0.0250,
+0.0150]**; mean spread delta was **+0.950** (CI **[-1.440,+3.258]**).
Control/candidate decision wall means were 85.9/207.7 ms (candidate max
1,075.5 ms), clock gate passed.

The preregistered development gate required >=10 action changes, clock pass,
positive MP mean, and bootstrap CI lower >0; the MP gates failed. Conditional
depth-2 is closed on this fresh cohort without retuning, official seed
reservation, or default change.

Artifacts: `M1478_conditional_depth2_local_diagnostic_preregistration.md`,
`M1478_development_diagnostic.json`, and
`mitsake/scripts/m1478_conditional_depth2_local_diagnostic.py`.
