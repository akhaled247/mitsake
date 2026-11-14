# M-344 results: rack-aware anchor bound

**Disposition:** The rack-aware relaxation remained admissible but was still nonselective. Reject anchor-level interval bounds as a pruning mechanism on this workload.

## Results

- 20/20 positions completed; exhaustive oracle covered **27,526 legal moves** and **1,174 anchors**.
- Bound violations: **0**.
- Median anchor pruning fraction: **0%**; none of the 20 positions met the registered 20% selectivity threshold.
- Minimum slack between a bound and the best move on legal anchors ranged from 24 to 84 points in the first five states; the optimistic interval can still combine mutually incompatible word geometry and premium opportunities.
- No search behavior changed.

Using the true rack multiset removed the impossible-all-10 assumption, but maximizing over every interval containing an anchor remained too loose. The transferable lesson is that useful bounds likely need to incorporate actual GADDAG prefix reachability and remaining-rack constraints during traversal, rather than a geometric interval relaxation.

## Artifacts

- [Preregistration](M-344_rack_aware_anchor_bound_preregistration.md)
- Raw audit: `M-344_rack_aware_anchor_bound_audit.json`
- Harness: `mitsake/scripts/m344_rack_aware_anchor_bound_audit.py`
- No competitive seeds, strength claim, or default change.
