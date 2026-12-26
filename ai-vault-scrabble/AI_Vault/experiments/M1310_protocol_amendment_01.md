# M1310 protocol amendment 01

**Before any game started:** the first smoke launch failed at process creation because `Start-Process` resolved the relative venv executable against the repository root. No Python runner, Macondo process, game, output panel, or outcome was produced. Seed 20302935 is retired and will not be reused. The venv executable is now verified at `mitsake/.venv/Scripts/python.exe`.

Use new smoke cluster 20302944 for the same two-arm, two-game-per-arm preflight. The already reserved main screen block 20302936-20302943 remains unchanged and uninvoked. All configs, criteria, output schema, and analysis stay frozen. If the corrected smoke passes, run the main screen once on its existing reserved block.
