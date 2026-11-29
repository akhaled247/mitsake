# M-847 results and disposition

**Outcome: transfer gate failed.** The frozen diagnostic completed all eight paired searches under its 240-second watchdog. This is not competitive-strength evidence.

## Result

The capture worker reached eight distinct live bag-empty states with at most six combined rack tiles after invoking ten local seeds; capture took 20.80 seconds. State and source hashes, deterministic state round-trips, tile conservation, lexicon identity, rack sizes, and legal-root counts passed before search.

All eight baseline/treatment pairs returned the same exact value and selected action, and each returned action passed a full game transition and tile-invariant check. None of the eight boards was symmetric under the tested main-diagonal transpose. Baseline and treatment node counts were identical on every state: 0/8 achieved the registered >=10% node reduction (gate: at least 4/8). The hypothesis therefore receives no transfer support in this reachable bagless sample, and the follow-on strength diagnostic is not authorized.

The registered process-CPU geometric ratio was 0.03021, but it is unreliable: native-call CPU readings fell on 15.625 ms increments and one completed treatment call measured 0.000 seconds. The value is a floor artifact, not evidence of a speedup. Descriptive geometric wall ratio was 0.993; wall was not a registered decision gate. We did not rerun or alter the frozen comparison.

## Scope and disposition

This result indicates that the main-diagonal key did not encounter reusable transposed states in these eight naturally generated bagless roots. It does not estimate how often such states occur in other game phases or under other play policies. Do not repeat on this cohort or tune the timing calculation against these outcomes. If symmetry canonicalization is reconsidered, it needs a materially different evidence-based mechanism or a separately preregistered representative reachability study.

No Macondo, official seeds, cloud processing, or NWL23 transfer was used. Champion and production defaults remain unchanged; no strength claim is made.

- Capture supervisor: 24.510 s, timed_out=False.
- Comparison supervisor: 18.105 s, timed_out=False.
- Raw pair data: `M-847_children/compare_worker/paired_results.json` (SHA-256 `4ab58e654b86bd13a62db882b04ff5a5d4f62a0bd17a81d01c97d5a438b56d42`).
- Cohort: `M-847_children/capture_worker/positions.json` (SHA-256 `0bf80b3e3457767c36fb11dc25e9fb0fc422940aa767c32106ca18f8e66b695c`).
- Reproduction command and full machine-readable disposition: `M-847_results.json`. The result is archived; do not rerun it.
