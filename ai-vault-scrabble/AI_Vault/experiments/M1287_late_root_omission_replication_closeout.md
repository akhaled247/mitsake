# M1287 closeout: late-game candidate omission

**Disposition: RARE LATE OMISSION REPLICATED; PROTOTYPE JUSTIFIED, NOT PROMOTION.** On 16 late-game views from clusters disjoint from M1286 (eight wins, eight losses), the D2 union-best root was outside production equity-six once. It occurred in a loss and exceeded the D2 equity-six best by **4.45 points**. No win view had an outside-equity-six best. Mean omission delta was 0.278 points/view; loss-minus-win was +0.556 with a 95% bootstrap CI of [0.000,+1.669]. The actual logged move's mean D2-reference regret was 2.305 points.

Combined with M1286's 12 phase-balanced views, this is two outside-equity-six D2 proxy-best roots in 20 late views, both in losses and neither in a win. The first was +15.03 points on its view; the replication was +4.45. The recurrence supports a bounded late-only candidate-admission prototype on further disjoint public positions. The low event rate, zero CI lower bound, and policy-dependent D2 reference prevent a strength claim or production change.

The independent audit verified the 16 unique clusters, disjointness from M1286, 32-world matrices, native/source hashes, omission counts, and bootstrap interval. Hidden racks and realized draws were not used. M1284 outcomes are exposed development labels only.

Artifacts: `M1287_late_root_omission_replication_preregistration.md`, preflight `M1287_preflight.json`, result `M1287_late_root_omission_replication.json`, audit `M1287_late_root_omission_replication_audit.json`, and runners `mitsake/scripts/m1287_late_root_omission_replication.py` / `m1287_late_root_omission_replication_audit.py`.
