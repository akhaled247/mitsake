# M809 disposition: bagless root pass is supported and preserved

**Outcome:** registered action-space/correctness hypothesis passed focused gates. **Strength status:** unknown. **Promotion:** none; route remains opt-in.

## Results

- Native restricted-root matching now treats `(false, [])` as pass and keeps it as an action through the standard apply/search path. Empty horizontal keys remain invalid.
- Broad-screen pruning protects a valid pass action alongside the top screen and any caller-protected roots.
- Python bagless candidate construction appends pass, maps a native pass selection back to `pass_move()`, and continues to use the first ranked legal play as the incomplete-horizon fallback.
- Rust focused test `shared_root_alpha_beta_matches_independent_candidate_searches` passed with pass added to the candidate vector. It verified all candidates as legal, full-width shared-root values/action against independent per-candidate continuations, broad-screen parity, and depth-one interruption parity. The same test also exercised pass retention in the protected shortlist.
- Release native extension rebuild passed with `mitsake/.venv/Scripts/python.exe -m maturin develop --release`.
- Focused Python suite passed: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m808_bagless_horizon_agent.py -q` — 7 passed. The bridge fixture confirmed the pass key is sent and a native-selected pass is returned; a zero-completion response still falls back to a legal play.

During integration, the first test run caught a diagnostic count that excluded the newly appended pass while counting valid candidates, and a test assertion used list syntax rather than the normalized tuple key. Both were corrected; the rerun passed. No search-value defect was found. One initial Rust test invocation also failed because the embedded Python runtime lacked `PYTHONHOME`; setting `PYO3_PYTHON` to the venv interpreter and `PYTHONHOME` to its base interpreter fixed the execution environment, after which the Rust test passed.

## Interpretation and limits

This resolves the M808 root action-space omission for pass and verifies bridge/search parity. It does not show that passing improves play, nor establish general competitive strength. Exchange is not legal with an empty bag (the engine requires at least seven tiles), so placement plus pass exhausts the legal root actions. All changes remain behind the existing default-off bagless configuration; no Macondo match or official seed was used.

## Reproduction

From repository root (the Python runtime environment variables are needed for the embedded-Python Rust test on this machine):

```powershell
$env:PYO3_PYTHON = (Resolve-Path 'mitsake/.venv/Scripts/python.exe').Path
$env:PYTHONHOME = 'C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path mitsake/scrabble_native/Cargo.toml shared_root_alpha_beta_matches_independent_candidate_searches
Set-Location mitsake
& '.venv/Scripts/python.exe' -m maturin develop --release
& '.venv/Scripts/python.exe' -m pytest tests/test_m808_bagless_horizon_agent.py -q
```

## Continuation

Keep the candidate opt-in. Next, once the execution host is resolved, preregister a fresh equal-compute competitive screen against the pinned M794 package. Preserve the pass action in the treatment and report pass frequency and phase/score conditions as diagnostics; do not tune on the confirmation seeds. Official seed 20297485 remains unreserved. M794 remains the latest valid competitive screen and missed its advancement gates.
