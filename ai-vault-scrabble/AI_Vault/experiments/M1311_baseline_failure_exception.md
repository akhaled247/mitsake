# M1311 native floor correctness gate

**Disposition: changed surface passes; full-suite baseline-failure exception applies.**

- Native crate: `cargo test --lib`, with `PYO3_PYTHON` set to the Mitsake venv interpreter, `PYTHONHOME` to its base prefix, and that prefix on `PATH`: **177 passed, 0 failed, 4 ignored**.
- Focused native floor suite: `tests/test_equity_lead_floor.py`: **7 passed**. It verifies the floor-enabled agent remains Rust-eligible, returns native static equity rank one, and completes all 24 configured rollout trials.
- Full native-backed pytest command (`SCRABBLE_NATIVE=1`, `.venv` Python, `pytest --tb=line --override-ini addopts= -q`): **2,024 passed, 11 skipped, 13 failed**.
- Replayed the exact 13 failing node IDs against detached frozen `HEAD` **7dac2743**, using the same venv and environment. **The same 13 nodes failed**. Failures cover unavailable Macondo v0.13.8 test assets, installed CLI subprocess import environment, stale M958/M959/root seed assertions, and M1013's pre-existing static-equity action-activation assertion. No candidate-caused new failure.

The M1013 node was run with the frozen baseline Python source and the built extension, which receives the new optional `equity_lead_floor=None` default; it failed the same action-difference assertion as the candidate run. This test's configuration has no lead floor, so the changed branch is not activated.

Evidence: full candidate pytest output, focused Rust/Python results, and exact baseline node replay in temporary detached worktree `C:\Users\abdul\AppData\Local\Temp\scrabble-m1311-baseline` (removed after audit). No tests were skipped or deleted to obtain these results.
