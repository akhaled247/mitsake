# M1322 closeout: sole-feasible skip misses registered time-confidence gate

**Disposition: CLOSED / REGISTERED GATE FAILED / OPT-IN SOURCE REVERTED.** The candidate remains unpromoted and is removed from engine code per the prospective protocol.

## Integrity and comparison

Both arms completed 32 seat-swapped games over 16 shared NWL23/WESPA clusters against pinned Macondo Zig v1.0.8 `go auto`, using four workers and matched 2,000 ms decision clocks. Independent outcome-excluding replay audits passed all 32 games per arm and the 2,050 ms decision limit. The fixed-seed (132201) cluster bootstrap was independently recomputed from raw panel/turn artifacts and matched the registered analysis exactly.

## Results

- Candidate-minus-control SearchAgent game-total decision time: **-306.66 ms/cluster**, 95% paired-cluster bootstrap CI **[-666.41, +46.24] ms**. Aggregate totals were **24,086.932 ms** control and **19,180.302 ms** candidate, a **20.37%** candidate time reduction. The confidence-interval upper bound is above zero, so the required 10% reduction with CI upper bound below zero **fails**.
- Candidate-minus-control match points: **+0.03125/cluster**, 95% CI **[-0.0625, +0.1250]**; W-D-L **15-0-17** vs **14-0-18**. Candidate-minus-control spread: **+11.531 points**, 95% CI **[-4.25, +28.156]**. Point means clear the registered nonnegative bars; neither interval establishes a strength gain.
- Shared public states: **268**, with **0** action changes. Candidate had **181/388** zero-simulation decisions, control **19/390**; **113** identical public states paired candidate zero simulations with control 24 simulations.

## Decision

The registered performance gate fails solely on the paired game-total time CI; the panel does not support a strength-superiority claim. Per the preregistered all-bars rule, remove the M1321 sole-feasible rollout-skip engine change and its panel switch. Keep all M1318–M1322 evidence and audit records. No champion default was changed. Main seeds 20302993–20303008 are consumed after both arms, blind audits and summary succeeded; smoke seed 20303009 remains invoked-retired.

Artifacts: `M1322_summary.json`, `M1322_main_control_audit.json`, `M1322_main_skip_audit.json`, both panel/progress/turn streams, and `M1322_source_freeze.json`.

## Rejection validation

The opt-in M1321 engine hunks were scoped-reverted from the four engine files; the generic `search_completed_simulations` turn telemetry remains. `cargo test --lib` passed **177**, failed **0**, ignored **4** after setting `PYO3_PYTHON` to Mitsake's venv and adding its base Python directory to `PATH`. `maturin develop --release` succeeded. Focused Python surfaces passed **17** tests. Full pytest collection reproduced the exact **16** missing `scipy`/`psutil` errors recorded on the frozen M1321 baseline; no new collection error. Source/extension no longer expose the skip flag. Evidence: console validation output and M1321 baseline logs `M1321_baseline_pytest_replay_mitsake_cwd.log` / `M1321_candidate_pytest_native_gate.log`.
