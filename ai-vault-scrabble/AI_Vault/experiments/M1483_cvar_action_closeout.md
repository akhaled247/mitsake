# M1483 closeout: lower-tail CVaR diagnostic failed

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1483 tested fixed-alpha lower-tail CVaR25 action selection versus expected
value on 48 fresh local NWL23/WESPA roots using 32 selection + 32 independent
held-out depth-1 legacy trial worlds per candidate. CVaR25 changed 7/48
actions (activation gate passed), but held-out mean legacy value delta was
**-0.378** (95% CI [-1.499,+0.574]) and held-out lower-tail CVaR25 delta was
**-0.294** (CI [-1.747,+1.134]). Both held-out gates failed; the fixed-alpha
CVaR route is closed on this cohort without retuning, official seed
reservation, engine/default change, or strength claim.

Artifacts: `M1483_cvar_action_local_preregistration.md`,
`M1483_development_diagnostic.json`, and
`mitsake/scripts/m1483_cvar_action_local_diagnostic.py`.
