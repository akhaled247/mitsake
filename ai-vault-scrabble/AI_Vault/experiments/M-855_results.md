# M855 results: no future information-set merges in the frozen short rollout

**Registered merge gate failed: 0/8 roots.** The experiment completed with full integrity and no timeout.

Capture produced eight fresh reachable roots from seeds 8550101-8550108, with bag counts 30-35 and 94-3,046 legal root plays. Capture worker took 21.22s; supervised parent took 25.92s. The complete state cohort was hash-frozen and independently checked for seed range, state hash, round-trip, rack/bag eligibility, tile conservation, public unseen accounting, and legal root plays before sampling.

All 128 determinized rollouts (16 per root) passed the legal two-decision path and reached the next own decision. At that decision, all 128 observable keys were singletons: **128 shared information groups and 128 determinization nodes**, with maximum group size 1. No future own-decision key was reached by two different hidden opponent racks. The registered gate required at least one qualifying merge on 4/8 roots; observed result was 0/8. Rollout parent took 52.44s under the 300s cap.

The fixed short rollout did not create cross-world continuation nodes to merge. This weakens the practicality of shared statistics at this particular one-reply horizon and Greedy policy. It does not test deeper horizons, other reply policies, or root action value; the root information set itself was shared by construction but was not the target gate. Do not increase depth or change the merge threshold on this cohort.

No Macondo, official seeds, cloud, competitive match, strength result, champion change, or production-default change. M794 remains the latest valid competitive screen.

Raw data and source/cohort freezes are under `M-855_children/`, `M-855_source_freeze.json`, and `M-855_cohort_freeze.json`. M853/M854 correction artifacts remain separate; M854 captured data are quarantined and were not reused by M855.
