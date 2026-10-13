# EX-011 — SearchAgent exact endgame (HY-012)

## Preregistered 2026-10-10 session 9

### Hypothesis HY-012

When the bag is empty, `SearchAgent` with `exact_endgame=True` has a higher score-rate against `GreedyAgent` than the same agent with `exact_endgame=False`, on ENABLE, holding search budget fixed.

### Rationale

Session 9 baseline (20 games, seed 20261010, 6×4): `search` scored 10–2–8 vs greedy (spread −2.5) and 9–0–11 vs heuristic (spread −18.6). Sampling opponent racks is unnecessary when `PublicView.unseen` is exactly the opponent rack. The existing `solve_exact` minimax should improve endgame decisions without midgame oracle access.

### Protocol

- Lexicon: bundled ENABLE path.
- Endgame: `wespa_double`.
- Games: 20, seed 20261010, alternate start (same as session 9 baseline).
- Agents: `search` vs `greedy`, candidates=6, trials=4.
- Compare: `search_exact_endgame` true vs false via `match_eval`.
- Success: score-rate improves by ≥0.10 with no increase in illegal moves (expect zero).
- Regression: full `pytest`; search still deterministic on opening fixture.

### Not claimed

- Tournament strength, CSW24, or beating heuristic overall from 20 games alone.
