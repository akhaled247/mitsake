# M1420 isolated development preflight

- Source: M1372 `public_view_before` records with bag count zero only; outcome and terminal fields were not read. Source SHA-256: `c181dbfd736458bf6eb6cf67ebbd384f90fc161390d9f15104685cb9e1de101c`.
- Two hash-selected 24-root sets were disjoint by source seed (48 distinct roots). Both used identical native depth-1 6x4 settings, with the override disabled/enabled and the same deterministic seed per pair.
- Activation/action changes: 1/24 and 2/24. All three triggered actions replayed as legal full-rack WESPA-double rackouts with strictly positive terminal spreads. The baseline actions were not evaluated for terminal outcomes; this is not a recovered-win or strength estimate.
- Initial timings always ran control before candidate and are not interpreted. A counterbalanced AB/BA rerun of the same 48 roots (21 candidate-first, 27 control-first) measured full-decision mean 46.735 ms control / 48.497 ms candidate; paired mean +1.762 ms, median -0.099 ms. No speed gain is established.
- JSON artifacts: `experiments/M1420_bagless_activation_screen.json`, `experiments/M1420_bagless_activation_disjoint.json`, and `experiments/M1420_bagless_orderbalanced_timing.json`.
- Correctness: six focused native unit tests passed; focused Python/Rust integration and parity checks passed (6 tests), including legal winning rackout and exact-draw fixtures on both engines; six focused Rust native tests and Python syntax compilation passed. The full pytest gate exited during collection with 15 import errors because this environment lacks scipy and psutil; no tests were skipped or edited, and no full-suite pass is claimed. requirements-dev.txt does not currently declare either test dependency.
- The earlier M1418 cycle note's claimed four-loss rackout cohort could not be traced to a source artifact and is excluded from this evidence.

A separate M1420 audit/analyze/freeze utility is prepared and syntax-checked; it has not been invoked. Next: after M1419 releases its source freeze, run a fresh seedless activation/clock smoke in the shared tree, then invoke the separately registered fair-clock Macondo comparison. The feature remains opt-in and no champion change is authorized.



