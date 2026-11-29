# M836 attempt 01: import-path stop before evaluation

The frozen script exited before entering `main` because `scrabble_engine` was not on `sys.path` when invoked from `mitsake/`. No scenario, rack world, policy outcome, Brier value, or result JSON was produced. This is an execution-entrypoint failure, not a hypothesis result. The preregistered exact scenarios are synthetic and no seed/data frame was exposed. Preserve the original source freeze. A one-line path amendment is required before a rerun.

Command: `cd mitsake; .\\.venv\\Scripts\\python.exe scripts/m836_exchange_policy_robustness.py`
Exit: 1; elapsed <1 second; error: `ModuleNotFoundError: No module named 'scrabble_engine'`.
