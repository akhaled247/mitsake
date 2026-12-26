# M1273 native root error decomposition closeout

Date: 2026-12-21

## Result

On 12 M1126 public views not selected for M1254 (four per phase), production
Rust depth1 6x4 choices were repeated over 16 paired random streams. Every call
completed 24 trials. Each view also used 64 shared legacy depth2 worlds, split
32/32 between discovery and holdout.

- Mean modal root share: raw 0.490; score guard enabled 0.880.
- Guard overrode 42.7% of paired choices.
- Against the discovery-best production-six root, raw choices scored -2.483
  held-out points/view on average; guarded choices scored -0.724.
- Guard-minus-raw held-out reference value was +1.759 points; cluster bootstrap
  95% interval [+0.061,+2.432] over seven represented source clusters.
- The discovery-best union root was outside production's six on 2/12 views.
  Their held-out differences versus the discovery-best production-six root were
  +4.585 and +1.873 points.

## Interpretation and limits

Raw root choice is unstable on these views, and guard-on choices are more
repeatable. The deeper reference favored guarded choices on this small sample,
but this proxy did not translate into a demonstrated Macondo gain in M1272; do
not pursue the guard as a strength improvement from M1273. Candidate admission
has a conflicting but actionable signal: two independent middle-game views
favored a root outside the production six, while M1254's earlier broader
development screen had negative average value for roots outside six. Root-pool
change is therefore unresolved and requires a fresh, cluster-disjoint
development comparison before any external panel.

The 32-world discovery and holdout halves are noisy estimates of a depth2
legacy objective, not game outcomes. Only seven source clusters were represented
after phase stratification; the bootstrap is descriptive. No M1253 protocol
outcomes or artifacts were used. No engine default or source behavior changed.

Evidence: `M1273_native_root_error_decomposition.json`, `M1273_analysis.json`,
runner `mitsake/scripts/m1273_native_root_error_decomposition.py`, and analysis
`mitsake/scripts/m1273_analyze.py`.
