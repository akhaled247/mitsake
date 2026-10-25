# M-163 — Mechanism fields on timeline diagnostics

**Change:** `scripts/game_timeline_replay.py` — `_stats_record()` emits optional:

- `match_margin_weight` when non-zero on `SearchAgent`
- `depth2_trial_rebalance_top_k` when `> 0`

**Verification:** `tests/test_game_timeline_replay.py::test_stats_record_mechanism_knobs_m163`

Default **EX-182** replay omits these keys (baseline court unchanged).
