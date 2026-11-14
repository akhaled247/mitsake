# Session 233 ? M-399 native runtime mismatch

M-399 collection started, but no game completed. The first Mitsake move failed because global Python imported an outdated `scrabble_native` package without the timing export required by the bridge. The process exited/reaped; trace empty; no M-310 or root analysis. Retire seeds 20266980-20267019, no retry.

Created `mitsake/.venv` with system site packages; `python -m maturin develop --release` rebuilt and installed the extension. Venv import exposes `last_depth2_root_movegen_ms`; four focused tests pass.

M-400 is reserved on fresh seeds 20267020-20267059 to run the unchanged registered two-finalist algorithm using the venv interpreter for collection, audit, and analysis.
