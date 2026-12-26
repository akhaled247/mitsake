# M1275 clocked depth-two development screen

Date: 2026-12-21

## Question

Does the existing native depth-two root policy use the available decision
budget to improve move choices over production depth1 6x4, on fresh public
development states? M1272 showed production depth1 6x4 is far below its 2 s
decision allowance. M1258 found no external gain from uniform 6x64 depth-one
sampling, and M1274 found no benefit from a broader root pool. This is a
different package: deeper continuation search under a bounded clock.

This is outcome-blind development only. No M1253 protocol outcomes, official
seeds, games, Macondo comparison, or champion change are in scope.

## Frozen method

- Select 12 playable M1126 control views (four early, four middle, four late)
  from source clusters not used by M1254, M1273, or M1274. Select one view per
  cluster at deterministic phase-stratified quantiles.
- Compare native depth1 6x4 production with native depth2 six-root/four-trial
  search. Use guard enabled, paired RNG seeds, identical public views, Rust,
  WESPA legacy transitions, and the existing `max_score` reply policy.
- Depth2 has a 1,800 ms search cap within a 2,000 ms whole-decision deadline
  and 100 ms reserve. Record charged wall time, completed depth-two work,
  cap/fallback status, legal action, and deadline overrun for each call.
- Evaluate each selected action using 64 independent shared legacy depth2
  reference worlds/root, split 32 discovery / 32 holdout. The primary metric
  is paired per-view holdout value (depth2 minus depth1), averaged across eight
  independent paired search streams and then across 12 source clusters.
- Report a 20,000-resample paired cluster-bootstrap 95% interval. Require all
  selected actions legal; any deadline over 2,050 ms is an integrity stop.
- Search RNG stream namespace is the registered base seed XOR `0x20000000`;
  common reference-world namespace is the base seed XOR `0x40000000`. Warm-up
  uses a separate seed and is excluded from analysis.

## Decision rule

GO_FURTHER to a separately preregistered fair-clock Macondo comparison only if
the mean holdout value delta is positive and its paired cluster-bootstrap 95%
lower endpoint exceeds zero, with no illegal actions and no deadline overrun.
Otherwise NO_ADVANCE. This proxy screen cannot support a strength claim or
champion default change. No criteria will be changed after results.
