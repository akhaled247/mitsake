# M1480 closeout: majority-of-three independent depth-1 searches failed

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1480 tested whether taking the modal action of three independent champion
depth-1 6x4 searches reduces seed-specific overrides better than the single
6x4 champion. On 48 fresh local NWL23/WESPA roots (three GreedyAgent prefix
plies from local seeds 914800001-914800120; 192 paired static-equity terminal
worlds), replicate agreement was unanimous on 36/48, two-same on 10/48, and
three-distinct on 2/48. The majority rule changed only **4/48** actions
(below the preregistered >=5 activation gate); candidate wall time was mean
295.5 ms, p95 410.6 ms, max 1,091.2 ms, so the clock gate passed.

Paired terminal proxy MP delta was **-0.00521** (95% root-cluster bootstrap CI
**[-0.03125,+0.01563]**) and spread delta **-1.401** (CI **[-7.375,+2.646]**).
The MP/CI gates failed; this majority-ensemble route is closed on this fresh
cohort without retuning, official seed reservation, or engine/default change.

Artifacts: `M1480_majority_ensemble_local_preregistration.md`,
`M1480_development_diagnostic.json`, and
`mitsake/scripts/m1480_majority_ensemble_local_diagnostic.py`.
