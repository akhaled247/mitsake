# Unit-suite baseline-failure exception for M1413–M1419 opt-in changes

Command run from `mitsake/` with `.venv/Scripts/python.exe`:

`python -m pytest --tb=line --override-ini addopts= -q`

- Candidate tree (uncommitted M1413–M1419 source changes): exit 2 after 7.95 s, 15 collection `ModuleNotFoundError` errors (missing `scipy`/`psutil`) with identical node list.
- Frozen baseline worktree at HEAD `80530a55`: exit 2 after 20.98 s, the same 15 collection errors and same node list.

The pre-existing baseline failure is named and reproduced; the candidate adds no new failures. Targeted changed-surface tests passed 35/35 (`tests/test_rust_endgame_aware_eval.py`, `tests/test_agents.py`, `tests/test_rust_search_parity.py`, `tests/test_rust_search_kwargs_matrix.py`, `tests/test_macondo_decision_wall.py`, `tests/test_search_score_sacrifice_guard.py`, `tests/test_search_endgame.py`). No tests were skipped, deleted or suppressed. This exception covers retaining the opt-in flags/tooling; it does not support any strength or adoption claim. Full logs in local temp `m1420_full_pytest.log` and `m1420_baseline_pytest.log` (not committed); hashes/status recorded in session log.