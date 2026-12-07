---
title: stack-score-spans implemented in score.rs; focused tests only
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans — implementation (no reservation, no paired)

User-requested implementation only. **No** seed reservation, candidate zip, full cargo/pytest, commit, or reset.

- File: `mitsake/scrabble_native/src/score.rs` only
- `cross_span`, `placement_score_total`, `placement_scored_play` use `[T; BOARD_SIZE]` plus lengths/slices; `score_word` still slice-based
- Singleton perpendicular still returns `None` faces (no one-letter dict check)
- Output `String`/`Vec` metadata kept
- Focused: `cargo test --lib score::` under `mitsake/scrabble_native` with `PYO3_PYTHON` = `mitsake/.venv/Scripts/python.exe`, `PYTHONHOME` = that interpreter `sys.base_prefix`
- Result: **7 passed**, 0 failed, 136 filtered (includes opening AT=4, HELLO=24)
- Proposed seeds **20298475** / **20298515** still **not reserved**
- HEAD `d4f07ba4`

Next (not this session): reserve both blocks, native-only candidate zip, paired 40, then keep/revert on prereg gates.
