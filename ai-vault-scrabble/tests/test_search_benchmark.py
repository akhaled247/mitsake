from pathlib import Path

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.search_benchmark import benchmark_position, PositionBench

ROOT = Path(__file__).resolve().parents[1]
TINY = ROOT / "tests" / "data" / "tiny.txt"


def test_benchmark_position_on_tiny_lexicon():
    from scrabble_engine.game import Game

    lexicon = Lexicon(["AT", "TA", "AA", "AE", "AI", "AO", "EA", "ETA", "ATE", "EAT", "TEA"])
    game = Game.new(lexicon, seed=1)
    spec = PositionBench("tiny_opening", None, game=game)
    report = benchmark_position(spec, lexicon, seed=0, candidates=2, trials=2)
    assert report["root_legal_moves"] >= 1
    assert report["greedy"]["wall_seconds"] >= 0
    assert report["search"]["stats"]["simulations"] == 4
