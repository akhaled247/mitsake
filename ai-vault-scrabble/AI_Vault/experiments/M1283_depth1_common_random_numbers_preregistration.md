# M1283: common-rack pairing at production depth1 6x4

## Hypothesis

At the same six roots and four samples/root, sharing each sampled opponent rack across root candidates reduces selection regret by lowering pairwise rollout noise. This is a variance-reduction test, not a raw trial-count increase. Motivation: M1282 estimated 2.536 points of four-trial regret on fresh M1272 views; M1258's 6x64 arm spent about 12x game time with no WDL gain. Existing `pair_trial_samples` support makes a no-extra-work candidate feasible. Prior M-1005 depth2 local benefit and M-1008 external failure make depth1 transfer uncertain.

## Frozen design

Select 12 M1272 raw public play views (4 early, 4 middle, 4 late) from source clusters disjoint from M1280 and M1282. Do not read terminal outcomes. For each view, score the equity-six roots on 32 common fresh hidden-rack samples to establish a full-32 depth1-utility reference. Compare two equal-work mechanisms:

1. Four independently sampled racks per root.
2. The same four sampled racks shared across all six roots (`pair_trial_samples=True`).

Use 16 deterministic four-rack replicates/view for both mechanisms. Also run 16 actual Rust SearchAgent choices/view with pairing off/on, each 6x4, 2,000ms requested deadline, same worker count and balanced seeds. Record decisions, per-root values, action changes, and wall time.

## Primary screen and limits

Primary diagnostic is independent-minus-paired mean selection regret against each view's full-32 depth1-utility best root. Require at least **0.50 points** mean reduction and a cluster-bootstrap 95% CI lower bound above zero to call the variance mechanism promising. Secondary: actual paired-minus-independent action regret against the same depth1 reference, decision time, and move-change rate. The reference is the production depth1 proxy, not W/D/L truth. No production switch, match-strength claim, official seed, or champion promotion follows from this screen. If promising, the next step is fresh paired terminal W/D/L confirmation at matched game-total time.

## Integrity

Namespace 128309041 for registered development racks; 128309042 for cluster bootstrap. Smoke uses a separate XOR namespace and is excluded. Save source/runner hashes, selected clusters, per-root/per-world values, sample schedules, agent decisions, times, and completion status. No outcomes are opened and no criteria change after results.
