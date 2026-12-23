# M1351 closeout: immediate rack-out exposure at the bag boundary

**Disposition: CLOSED / ADVANCE GATE FAILED. No terminal-value screen or strength inference.**

The outcome-blind scan used only preregistered public fields from the independently audited M1350 control and treatment turn telemetry. Input and native-extension hashes matched the frozen record. No game-result, terminal-result, post-move score, or hidden-rack field was read.

There were 121 Mitsake public states with 1–6 tiles in the bag and 89 visible actions that emptied it. The fixed public-root rule selected 28 roots from 28 distinct seed clusters. Across 128 physically weighted opponent-rack/bag partitions per root, six clusters had at least one immediate losing rack-out opportunity; mean estimated loss exposure was 1.81%. The median score cost of the highest-scoring non-emptying alternative was 9.5 points.

The preregistered gate required at least 10 clusters with eligible roots, at least five with a sampled losing rack-out, mean exposure of at least 5%, and median static score cost at most 10. Root coverage, threat-cluster count, and score-cost gates passed; mean exposure failed at 1.81%. No sample rack letters were saved. This screen is descriptive and its 128 partitions per root are a bounded sample, so it does not prove the event is impossible or estimate game-level win rate.

Evidence: preregistration `M1351_bag_empty_boundary_preflight_preregistration.md`, frozen outcome-blind output `M1351_bag_empty_boundary_preflight.json`, and runner `mitsake/scripts/m1351_bag_empty_boundary_preflight.py`.
