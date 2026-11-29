# M867 disposition: fixed policy population did not improve source coverage

**Primary family:** Data, opponent characterization, and empirical behavioral models. **Result:** registered source-coverage gate failed. **Strength:** not measured.

The 128-game-per-arm paired local frame completed with all integrity checks. The four-profile Greedy/Heuristic population yielded only one even/odd parity-common descriptor cell, versus two for fresh GG controls, and both arms had the same four-cell union. The primary gate required treatment coverage >=4 and at least two cells above control. Eligible-root rate was 10/128 for treatment and 9/128 for control; the small rate increase did not improve coverage. No state or value data was saved.

This closes the exact GG/GH/HG/HH source-population mechanism at 128 paired seeds. Do not expand the population, increase the frame, tune descriptors, or reuse M867 seeds. The result suggests the low-bag coverage bottleneck is not removed by this basic profile mixture; descriptor support may be dominated by tile-count/world/branch constraints or the chosen profile family, but those are new hypotheses, not findings from this test.

M865 QD remains untested because its fixture-coverage gate failed before root capture/value computation. M740/M819/M821/M830 and M865 cohorts remain excluded from new evaluation. Continue with a fresh three-family slate and a materially different mechanism for generating/evaluating counterexamples. Champion remains `champion-guarded-legacy-depth1`; M794 remains the latest valid competitive screen. No production changes.

Descriptor audit caveat: the reused descriptor has at most nine feasible cells and includes an invariant occupancy dimension; the M867 threshold of four cells was attainable. Retain M867's registered narrow-population result, but do not interpret it as validating M865's impossible 16-cell gate or as general evidence about all source populations.
