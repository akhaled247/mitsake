"""EX-049 Macondo confirmation panel — seed guards only (no match in CI)."""

from scrabble_engine.benchmark_seeds import validate_panel_seeds

BASE_SEED = 20261901
GAMES = 40


def test_ex049_seeds_held_out():
    assert validate_panel_seeds(BASE_SEED, GAMES) is None
