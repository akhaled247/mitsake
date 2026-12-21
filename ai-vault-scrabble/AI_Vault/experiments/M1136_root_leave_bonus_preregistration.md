# M1136 fixed root-leave bonus screen

Status: preregistered before selecting the new cohort or evaluating the candidate. Development diagnostic only; no match seeds.

## Hypothesis

The M1126 depth-2 policy selects lower common-KLV rack leaves than Quackle and than its own static-equity alternatives. Adding a fixed **0.5 × KLV2(root leave)** to the rollout mean may recover some rack-retention value without replacing depth-2 continuation evaluation. If the candidate fails the held-out gates, do not tune the bonus on this cohort.

## Frozen cohort and candidate set

Select 12 legal Mitsake views from M1126 depth-2 traces in clusters 13–40 only, four early (bag >=45), four middle (20–44), and four late (7–19), from distinct clusters. Use the earliest eligible public play view in each chosen cluster and phase. Selection code may inspect public view, recorded action legality, cluster, and trace order only; no outcomes or other actor's rack. Freeze view/action hashes before utility evaluation.

At each view freeze the six highest `score + local NWL23 KLV2 leave` legal roots. Both arms use identical roots, legacy EX-017 depth-2 trial semantics, max-score replies, tie breaks, and trial utility. Baseline selects by mean discovery utility. Candidate selects by mean discovery utility plus exactly 0.5 times that root's KLV2 leave (computed before refill). No parameter fitting or further search is permitted on this cohort.

## Paired development screen

Sample 16 discovery and 32 held-out opponent racks per view from the public unseen multiset using deterministic SHA-256 world IDs. All six roots and both selection arms share the same sampled opponent rack for each discovery world. Select one root per arm on discovery worlds, ties resolved by frozen static-equity order. Evaluate both selected roots on the same held-out opponent racks under the unchanged legacy depth-2 utility. Report paired utility deltas, action changes, root-leave changes, legal/inventory checks, and p90 per-view wall ratio.

## Advance gates

Advance to an opt-in implementation only if: (1) action changes in at least 3/12 views; (2) held-out mean utility delta >= +2.0 and hierarchical two-level bootstrap 95% percentile CI (resample views, then worlds within view; 10,000 reps, seed 1136) has lower bound >0; (3) action changes occur in all three phases and no phase mean is below -2.0; (4) p90 per-view wall ratio <=1.10; and (5) all sampled racks and public inventories conserve tile counts. Otherwise close with no engine source change. A pass is a proxy screen only, not a strength result or champion change.

## Limits and artifacts

This reuses archived development games but selects new public views from unused M1126 clusters. Historical outcomes remain unopened by cohort selection. The max-score rollout is a shallow proxy and cannot establish game strength. Persist frozen fixtures, per-world results, runner, and closeout. Do not change gates after results.
