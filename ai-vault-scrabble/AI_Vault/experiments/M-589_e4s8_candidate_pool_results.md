# M589 results: bounded E4+S8 candidate pool

**Disposition:** Opt-in implementation correctness screen passed. No competitive match or strength evaluation was run.

## Verified behavior

Added candidate-pool mode `equity4_score8`, which returns the deduplicated union of the four highest static-equity moves and eight highest immediate-score moves, sorted by the existing static-equity/score/tie order. It returns at most 12 roots. Existing `equity_score_union` logic remains unchanged.

The focused test independently reconstructed expected sets and verified exact membership/order, a score/equity-disjoint case, tied scores, blank-tile generation, a position with fewer than 12 legal plays, the unchanged existing union, and legal choices through both the native and Python fallback search paths. Both paths received identical candidate IDs. The focused test passed. Both Macondo panel and timeline-replay CLIs accept the new value. The release extension built successfully before freezing; six existing Rust dead-code warnings remain.

The feature remains opt-in. No default, EX-182 configuration, champion, or promotion gate changed.

## Reproduction

- Preregistration: `M-589_e4s8_candidate_pool_preregistration.md`.
- Implementation freeze: `M-589_implementation_freeze.json`.
- Focused test: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_depth2_rollout.py -k equity4_score8_candidate_pool_membership_and_engine_paths -q` from `mitsake/`.
- CLI checks: `mitsake/.venv/Scripts/python.exe scripts/ex043_macondo_panel.py --help` and `mitsake/.venv/Scripts/python.exe scripts/game_timeline_replay.py --help`; both list `equity4_score8`.
