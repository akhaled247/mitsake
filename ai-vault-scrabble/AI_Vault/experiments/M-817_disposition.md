# M817 disposition: parallel bagless root search

**Status: performance gate not met; research route remains opt-in.** This is a local development/performance diagnostic, not evidence of greater playing strength.

## Frozen claim and result

M817 preregistered four-worker principal-variation scouts for shortlisted bagless root continuations, preserving the serial common-depth action/value while reducing wall time under a 6,000 ms cap. The only timed states were the eight frozen M816 fixtures; no new seeds, Macondo helper, match, cloud transfer, or official seed were used.

- Rust deterministic fixture verification passed for serial/parallel selected action and value at each maximum completed depth 1-4. A deterministic stop after completed depth one returned a legal incumbent and completed value. The release extension built; the eight focused M808/M809/M817 Python tests passed, including opt-in worker validation and bridge routing. Every timed action was legal and preserved tile invariants.
- On the eight paired timed decisions, selected actions matched 8/8. Same-budget completed depths matched 7/8; the one mismatch was parallel depth 6 versus serial depth 4, which is descriptive anytime progress rather than a parity defect. Both arms used the same 6,000 ms search cap.
- Treatment/control median wall ratio was **0.846** (maximum **1.9998**), missing the preregistered <=0.75 gate. Geometric mean process-CPU ratio was **0.547** (maximum **2.181**), passing the preregistered <=1.35 CPU gate. The implementation reduced work substantially on two states but was nearly 2x slower on another despite similar nodes; this heterogeneity is material.
- The runner's `correctness_gate_pass` field is false because it folded equal completed depth under a fixed time cap into correctness. That was stricter than the preregistered correctness rule. Do not interpret it as a move/value parity failure: deterministic serial-vs-parallel action/value checks passed at fixed depths. The runner field is retained unchanged for auditability; this disposition separates semantic correctness from time-to-depth behavior.

## Interpretation and decision

The PV-scouter mechanism appears to preserve decisions at tested fixed depths and reduce aggregate CPU work, but fails the registered wall-time advancement gate. Eight reused development fixtures cannot establish strength, generality, or reliable runtime improvement. Keep the implementation reachable only through the existing default-off bagless option with `bagless_horizon_workers=1` by default. Do not promote or retune on M816 fixtures. Preserve the four-worker route as a correctness-verified stepping stone, not as the preferred runtime configuration.

The large per-position spread means the next experiment should isolate *why* speculative root work improves node pruning in some positions yet causes latency regressions in others. A new preregistration must use distinct local development states and separately measure root candidate workload skew, task/thread overhead, and elapsed time at common completed depths. Do not alter M817 thresholds or reuse these eight states as confirmation data.

## Reproduction

From `mitsake/` on the recorded Windows/Python 3.13 environment:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests\test_m808_bagless_horizon_agent.py -q
.\.venv\Scripts\python.exe scripts\m817_parallel_bagless_search.py --preflight
.\.venv\Scripts\python.exe scripts\m817_parallel_bagless_search.py
```

The runner refuses to overwrite artifacts. Its input hashes and the result/progress artifacts are recorded in `external_runs/M817/`. The focused native parity/interruption test can be run from the repository root with the Python runtime path set for Rust test embedding:

```powershell
$env:PYTHONHOME='C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path mitsake/scrabble_native/Cargo.toml shared_root_alpha_beta_matches_independent_candidate_searches -- --nocapture
```

Champion, production defaults, promotion thresholds, seed reservations, and benchmark definitions are unchanged. No commit was made.
