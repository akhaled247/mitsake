# M917 Cloud worker profile

All twelve fixed-work positions passed legal-action, selected-action, complete-trial, fallback and cap parity. The host reports five logical CPUs, but both the four-worker request and the five-worker request yielded four observed native worker slots; the Rust runtime's available parallelism cap prevented this profile from comparing distinct worker counts.

| Measure | Result |
|---|---:|
| Geometric wall ratio, request 5 / request 4 | 0.760 |
| Two-sided 95% Student-t CI on log ratio | [0.466, 1.238] |
| Median position wall ratio | 0.919 |
| Geometric process-CPU ratio | 0.835 |
| Same legal action / same work | 12/12 |
| Observed native worker slots | 4 for both requests |

The wall and CPU ratios are descriptive of this noisy run; the interval crosses one, and the effective worker counts are identical. M917 therefore supplies **no evidence that five workers outperform four on this host** and does not authorize a Macondo competitive screen. No strength inference is possible from this local fixed-work profile. See `results.json` for position-level values and `source_freeze.json` for host and source hashes.
