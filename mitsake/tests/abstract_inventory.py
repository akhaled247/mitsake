"""Explicit 100-tile distributions for small all-A oracle trees.

Keep the artificial alphabet out of production serialization. Each fixture
conserves its own exact quantities, including both blanks, on every transition.
"""
from collections import Counter

from scrabble_engine.game import Game


def repeated_a_game(lexicon, *, seed: int, other: str):
    class RepeatedAGame(Game):
        _inventory = Counter(other) + Counter({"A": 98 - len(other), "?": 2})

    return RepeatedAGame(lexicon, seed=seed)
