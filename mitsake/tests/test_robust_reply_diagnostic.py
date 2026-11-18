from collections import Counter
import random
import time
from dataclasses import replace

import pytest

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.robust_reply_diagnostic import (
    M673_REPLY_MODELS,
    evaluate_reply_model_world,
)
from scrabble_engine.agents import _board_after, _depth2_trial_value
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
from scrabble_engine.search_stats import SearchStats


def test_each_frozen_reply_model_uses_the_same_depth2_trial_semantics() -> None:
    lexicon = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT", "HAT"])
    game = Game.new(lexicon, seed=7)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, lexicon)[0]
    bag = Counter(view.unseen)
    rack = []
    pool = [letter for letter, count in bag.items() for _ in range(count)]
    random.Random(19).shuffle(pool)
    for letter in pool[:view.opponent_rack_size]:
        bag[letter] -= 1
        rack.append(letter)
    from scrabble_engine.tiles import Tile
    opponent_rack = [Tile("?", True) if letter == "?" else Tile(letter) for letter in rack]

    values = {
        model: evaluate_reply_model_world(
            view, move, opponent_rack, reply_model=model, rng_seed=101
        )
        for model in M673_REPLY_MODELS
    }
    assert set(values) == set(M673_REPLY_MODELS)
    assert all(isinstance(value, float) for value in values.values())
    assert values["max_score"] == evaluate_reply_model_world(
        view, move, opponent_rack, reply_model="max_score", rng_seed=101
    )
    assert all(value == evaluate_reply_model_world(
        view, move, opponent_rack, reply_model=model, rng_seed=101
    ) for model, value in values.items())


def test_native_max_score_diagnostic_matches_python_without_refills() -> None:
    lexicon = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT", "HAT"])
    game = Game.new(lexicon, seed=7)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, lexicon)[0]
    pool = [letter for letter, count in Counter(view.unseen).items() for _ in range(count)]
    random.Random(37).shuffle(pool)
    from scrabble_engine.tiles import Tile
    rack = [Tile("?", True) if letter == "?" else Tile(letter) for letter in pool[:view.opponent_rack_size]]
    terminal_bag_view = replace(
        view,
        unseen=Counter("?" if tile.is_blank else tile.letter for tile in rack),
        bag_count=0,
    )

    native = native_diagnostic_depth2_trial_value(
        terminal_bag_view, move, rack, seed=29, transition="legacy", reply_model="max_score"
    )
    stats = SearchStats()
    python, complete = _depth2_trial_value(
        terminal_bag_view,
        move,
        _board_after(terminal_bag_view.board, move),
        rack,
        random.Random(29),
        stats,
        started=time.perf_counter(),
        cap_ms=float("inf"),
        reply_eval="max_score",
    )
    assert complete
    assert native == pytest.approx(python, abs=1e-6)
