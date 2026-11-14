# M501 seed and seat mapping audit

Source inspected before collection:

- `mitsake/scrabble_engine/game.py`: `Game.__init__` creates `random.Random(seed)`; `Game.new` shuffles the canonical tile bag once, deals seven tiles to seat 0, then seven to seat 1.
- `mitsake/scrabble_engine/macondo_match.py`: `play_search_vs_macondo` creates `Game.new(lexicon, seed=game_seed)` and sets `search_seat = 0` for even `game_index`, otherwise seat 1. No other initial game construction depends on `game_index`.
- `mitsake/scripts/ex043_macondo_panel.py`: M501 mode schedules adjacent entries with the same seed and sequential indices, yielding (seed, 0) then (seed, 1).
- `mitsake/scripts/run_bench_external.py`: the M501 manifest path validates result count, exact ordered seeds (including intentional duplicates), and preserves both records instead of collapsing on seed.

Therefore each pair starts from the same deterministic shuffled bag and seat-indexed initial racks, while the agent-to-seat assignment is reversed. Subsequent play and the resulting opponent CGP states diverge; no claim of common random numbers after the initial position is made. The per-pair spread difference is the preregistered primary endpoint.

No game data were collected for this audit. Preregistration: `M-501_seat_swap_diagnostic_preregistration.md`.
