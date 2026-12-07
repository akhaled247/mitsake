# 2026-12-05 M952 correctness: occupied equivariance and ranking fallback

## Occupied constructed state

Constructed NWL23 board (not game-result data): center `A` at (7,7), `T` at (7,8) and (8,7). Occupied and byte-transpose-symmetric. Every legal play has a transpose with identical words, score, leave, and blank flags. Applying a non-diagonal play and its transpose yields transposed boards and equal scores/racks/bag/turn/end. Same-seed fixed-world depth-2 values match for one such pair.

## Partial root ranking

M952 court still forbids `total_decision_deadline_ms`, `search_cooperative_movegen_deadline`, and any cap other than 6000 ms. Native court also forbids `include_root_gen_in_cap`, so cooperative ranking-interrupt cannot fire on the registered treatment path without violating the court.

Extracted production helper `legal_move_after_partial_root_ranking`: first partial-ranked play, else score-ordered legal fallback from the full list. Used at the existing interrupt/partial-rank return sites (same choice as before). Tests: empty partial → score fallback; partial first → that legal play; empty universe → None.

Residual runtime: in-search 6000 ms trial cap-hit with the flag on is not proven by a wall-clock test (would be flaky or would require changing the frozen cap).

## Commands

- `cargo test --lib symmetric_root_support -- --test-threads=1` in `mitsake/scrabble_native`: 5 passed
- `cargo test --lib root_ranking_deadline -- --test-threads=1`: 4 passed
- `mitsake/.venv` pytest `tests/test_rust_m952_symmetric_root_support.py` + `test_agents.py::test_symmetric_root_support_is_default_off_and_guarded_to_m952_court`: 9 passed
- No maturin rebuild of the installed extension (Python path unchanged; helper is equivalent choice)
- No match, panel, seed, network, commit, or source freeze

## Unproven (prereg §5 and remaining)

Release freeze/preflight, arm-parity except root list, in-search 6000 ms trial cap-hit with the flag on, and any strength/time claim. Option remains default-off.
