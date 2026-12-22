# M1283 closeout: common-rack pairing at depth1 6x4

**Disposition: INCONCLUSIVE MECHANISM SCREEN / NO DEFAULT CHANGE.** At fixed six roots and four trials/root, the 16-replicate paired-rack simulation reduced mean depth1-reference regret by **0.534 points** versus independent root samples, but the cluster-bootstrap 95% CI was **[-0.038, +1.036]**. The registered gate required a reduction of at least 0.50 with a strictly positive lower bound; it failed. Actual Rust SearchAgent choices showed a **0.736-point** paired-minus-independent regret reduction, also uncertain (95% CI **[-0.085, +1.588]**). Pairing changed the selected action on **43.8%** of matched calls.

Mean decision time was **67.9 ms** independent vs **54.0 ms** paired; max call was **369.8 ms**. Pairing did not spend more clock. The paired mechanism is still plausible, with point estimates close to M-1005's earlier local effect, but M-1008 had no external depth2 gain and this depth1 screen does not establish W/D/L improvement. Do not change defaults based on this screen.

All 12 clusters were disjoint from M1280 and M1282, all six roots shared the saved 32-world reference matrix, and the independent audit reproduced both regret intervals and actual-choice coverage. Only M1272 raw-turn telemetry was used; no M1272/M1253 outcomes were read. No seeds were reserved or consumed.

Artifacts: `M1283_depth1_common_random_numbers_preregistration.md`, result `M1283_depth1_common_random_numbers.json`, audit `M1283_depth1_common_random_numbers_audit.json`, runner `mitsake/scripts/m1283_depth1_common_random_numbers.py`, and audit runner `mitsake/scripts/m1283_depth1_common_random_numbers_audit.py`.
