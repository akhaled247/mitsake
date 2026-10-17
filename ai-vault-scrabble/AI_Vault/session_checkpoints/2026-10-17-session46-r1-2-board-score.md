# Session 46 — R1-2 board/score parity

**Date:** 2026-10-17  
**git:** dirty tree

## Done

- PyO3 `score_placements` + `native_score_placements` bridge; `ScoredPlacement.words` in Rust.
- `tests/test_rust_board_parity.py` (5 cases): unit fixtures + `sample_opening` + crowded greedy.
- `cargo test`: board anchors + score opening/HELLO.

## Gates

- `pytest tests/test_rust_board_parity.py tests/test_scoring.py` — 18 passed
- Full `python -m pytest --tb=line --override-ini addopts= -q` — **257 passed**, 1 skipped

## Next

- **R1-3** game rules parity (`test_rust_game_parity.py`)

`DONE|R1-2|ok|pytest=257;next=R1-3`
