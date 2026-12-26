# M1275 clocked depth-two development closeout

Date: 2026-12-21

## Result

The comparison used 12 cluster-disjoint M1126 public views (four each in
early, middle, and late phases), eight paired native search streams per view,
and 64 common reference worlds/root split 32/32. Depth1 and depth2 both used
six equity roots and four trials; depth2 had a 1,800 ms internal cap within a
2,000 ms total decision deadline.

Depth2 minus depth1 holdout value was -0.201 points/view, with a 20,000-resample
cluster-bootstrap 95% interval [-1.240,+0.542]. The preregistered positive mean
and positive lower-interval gate failed. No search cap was hit, no fallback
trials occurred, and no call crossed the 2,050 ms integrity limit. Mean
per-view decision time was 87.2 ms for depth1 and 278.5 ms for depth2.

## Decision and limitations

**NO ADVANCE** for this fixed depth2 package. It used about 3.2x the measured
decision time without improving the held-out reference value. No source,
default, seed, or external-strength claim follows.

The runner enforced the 2,050 ms call limit and saved per-view mean elapsed
times, cap/fallback counters, and aggregate overrun count, but did not persist
each individual call duration. This is enough to establish zero overrun for
this screen (the run completed), but is weaker timing evidence than the
preregistration requested. Retain per-call times in future timing screens.
The depth2 legacy reference is a proxy, and the confidence interval includes
both material loss and modest gain.

Evidence: `M1275_depth2_clocked_development.json`, preregistration, and
`mitsake/scripts/m1275_depth2_clocked_development.py`.
