# Checkpoint: M817 parallel bagless endgame search

M817 is closed. The four-worker root-scouter implementation is correctness-verified at fixed depths 1-4: serial and parallel actions and values match; a deterministic interruption after depth one preserved a legal completed-depth result. Release build succeeded. Eight focused Python tests passed, covering the opt-in guard and native bridge. No defaults or champion changed.

The timing run used only the eight M816 development fixtures, each with a 6,000 ms search cap. Actions matched 8/8, timed completed depth matched 7/8, median treatment/control wall ratio was 0.846 (registered limit <=0.75, missed), and geometric mean process-CPU ratio was 0.547 (registered limit <=1.35, passed). Maximum wall ratio was 1.9998 and maximum CPU ratio 2.181. Two states had pronounced node-work reductions; one similar-node state was about twice as slow. These results are cost diagnostics only, not strength evidence. See `experiments/M-817_disposition.md` and `external_runs/M817/`.

`m817_parallel_bagless_search_results.json` retains a `correctness_gate_pass=false` runner field because that field treated equal depth under a fixed wall cap as correctness. The preregistered correctness condition is fixed-depth deterministic action/value parity, which passed in the native test. The disposition explains this reporting mismatch; do not rewrite the raw result.

## Current state

- M794 remains the latest valid competitive result and did not advance. M795/M796 were host/power failures without strategic inference.
- M808/M809 bagless route and M817 parallel route remain default-off. `bagless_horizon_workers=1` remains the default.
- NASPA/NWL23 ephemeral cloud-processing rights remain unresolved. Keep licensed assets local; do not invoke or reserve official seed 20297485.
- No commit, push, or publication was made. The worktree already contained extensive unrelated edits; preserve them.

## Reproduction

From repository root, the focused native parity test needs the Windows Store Python home for embedded PyO3 initialization:

```powershell
$env:PYTHONHOME='C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path mitsake/scrabble_native/Cargo.toml shared_root_alpha_beta_matches_independent_candidate_searches -- --nocapture
```

From `mitsake/`, the release extension and focused Python checks were:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests\test_m808_bagless_horizon_agent.py -q
.\.venv\Scripts\python.exe scripts\m817_parallel_bagless_search.py --preflight
.\.venv\Scripts\python.exe scripts\m817_parallel_bagless_search.py
```

The runner refuses to overwrite existing artifacts. `external_runs/M817/m817_artifact_manifest.json` records final artifact hashes.

## Next experiment

M818 should preregister a latency diagnosis on a new local fixture cohort, not reuse M816 for tuning or confirmation. Measure serial and parallel at common fixed depths and collect per-root candidate nodes, CPU, and wall time. Separate alpha-beta work reduction from worker/task overhead and root workload skew. Freeze thresholds before observing the new cohort. The goal is to explain the wall-time heterogeneity before proposing a new treatment; do not promote M817 based on its aggregate CPU reduction.
