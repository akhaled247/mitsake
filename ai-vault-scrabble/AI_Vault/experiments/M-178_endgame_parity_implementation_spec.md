# M-178 — Endgame parity implementation spec

**Extends:** M-98, M-152, M-147 determinism contract

## Goal

Fixture-level agreement between our **`solve_exact` / `native_solve_exact`** path and documented Macondo simming EG eligibility — without claiming ladder spread parity.

## Slice 1 (M-179)

| Deliverable | Detail |
| --- | --- |
| **Eligibility audit** | `public_view_exact_eligible` vs harness `D-NWL23-SIM-1PLY-EG` — log both flags on frozen late-game CGPs |
| **Move agreement** | ≥2 oracle witnesses from `tests/test_endgame_oracle.py` + 1 **late** fixture derived from M-146 ply with `bag≤10` |
| **Tests** | Extend `test_rust_endgame_parity.py` with `exact_endgame=True` on one late fixture when replay stable |

## Harness fixtures

- Reuse `finished_game` builders in `test_endgame_oracle.py`
- Add `tests/fixtures/late_game_m146_ply.json` (minimal CGP-derived board) when M-147 replay stable; else oracle-only

## Out of scope

- Macondo subprocess negamax move-by-move match
- Champion `exact_endgame` default flip
- EX-202 unless M-179 tests green

## Success (M-180)

≥3 timeline seeds with `phase=late` cited; eligibility mismatches documented with cap-hit correlation.
