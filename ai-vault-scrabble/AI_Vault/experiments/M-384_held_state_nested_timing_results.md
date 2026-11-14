# M-384 results: held-state nested search timing

## Protocol outcome

The frozen selector found 10 unique public positions in the M-377 M-310-passing trace. All three arms produced the same 12 legal root IDs on every repetition. All requested calls completed, with no fallbacks or cap hits. No selected move, candidate value, outcome, or spread was analyzed.

The study compared uniform96, paired96, and paired144 on each state, with three timed repetitions per arm and one excluded warm-up per arm. The M-384 implementation freeze predates the first warm-up. Raw per-run telemetry is in `M-384_held_state_nested_timing_results.json`; the concise analysis and artifact hashes are in `M-384_held_state_nested_timing_analysis.json`.

## Primary timing ratios

Ratios are paired allocation divided by uniform96. Each state uses the median of its three repetitions; the table summarizes the 10 state ratios. Bootstrap intervals resample states 10,000 times and are descriptive.

| Measure | Paired96 / uniform96 | Paired144 / uniform96 |
|---|---:|---:|
| Root movegen | **0.991** [0.957, 1.076] | **0.984** [0.948, 1.012] |
| Native post-root | **0.959** [0.913, 1.049] | **1.514** [1.398, 1.567] |
| Full native call | **0.959** [0.913, 1.049] | **1.509** [1.395, 1.560] |
| Full `SearchAgent.choose` | **0.952** [0.916, 1.023] | **1.462** [1.365, 1.514] |

The 96-call paired and uniform arms had similar measured cost; the intervals include parity. At 144 calls, the full decision took about 46% longer than uniform96. Root-movegen remained near parity, while native post-root work rose about 51%. This independently reproduces M-382's roughly 1.45 full-decision ratio on a new state cohort and identifies the added native search work as its main source.

## Interpretation and next action

H1 is supported on this 10-state timing cohort: root movegen was stable across arms, and additional calls increased native post-root time. This validates a cost mechanism, not playing strength or general compute parity. The 96-call paired allocator showed no time premium, but M-380's five-game screen already failed its continuation threshold; do not repeat that strength comparison unchanged.

Next, test whether the paired sequential selection signal observed by M-377 survives at a **96-evaluation per-root budget** on its development roots, using independent discovery/holdout streams and explicitly classifying reuse as exploratory. A successful mechanism result would still require a new competitive-strength experiment on fresh allowed seeds beginning at `20266819`.

No champion/default/EX-182/promotion changes.
