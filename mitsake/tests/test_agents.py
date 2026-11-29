import random

import pytest

from scrabble_engine.agents import GreedyAgent, HeuristicAgent, RandomAgent, SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.evaluate import exposure_penalty, leave_value
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile
from scrabble_engine.evaluate import equity


WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def test_search_agent_rejects_zero_candidate_support():
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        SearchAgent(candidates=0)


def test_native_search_entrypoints_reject_zero_candidate_support():
    native = pytest.importorskip("scrabble_native")
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        native.search_choose(bytes(225), [], [], [], 0, 0, 0, 4, False, random.Random(0))
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        native.search_choose_depth2(
            bytes(225), [], [], [], 0, 0, 0, 4, 1.0, False, random.Random(0)
        )


def test_leave_preferences_are_the_placeholder_model():
    assert leave_value(["?"]) > leave_value(["Z"])
    assert leave_value(["Q", "U"]) > leave_value(["Q", "A"])
    assert leave_value(list("AEIOU")) < leave_value(list("AEIRST"))


def test_opening_a_triple_word_is_penalised():
    penalty = exposure_penalty(Board(), [Placement(0, 1, "A", False)])
    assert penalty == 3.0


def test_greedy_takes_the_highest_score_and_heuristic_takes_max_equity():
    game = Game.new(WORDS, seed=0)
    game.racks[0] = [Tile(letter) for letter in "ATE"]
    # Keep the removed tiles somewhere so the 100-tile invariant still holds.
    displaced = []
    while len(game.racks[0]) > 3:
        displaced.append(game.racks[0].pop())
    # The constructor above replaced the rack; rebuild from the original deal instead.
    game = Game.new(WORDS, seed=0)
    original = game.racks[0] + game.racks[1] + game.bag
    wanted = []
    for letter in "ATE":
        for index, tile in enumerate(original):
            if not tile.is_blank and tile.letter == letter:
                wanted.append(original.pop(index))
                break
    game.racks[0] = wanted
    game.racks[1] = original[:7]
    game.bag = original[7:]
    game.assert_tile_invariant()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    greedy = GreedyAgent().choose(view)
    heuristic = HeuristicAgent().choose(view)
    assert greedy.score == max(move.score for move in plays)
    assert equity(view.board, view.rack, heuristic) == max(
        equity(view.board, view.rack, move) for move in plays
    )


def test_full_game_conserves_tiles_and_search_is_deterministic():
    game = Game.new(WORDS, seed=11)
    agent = RandomAgent(seed=3, mode="plays")
    steps = 0
    while not game.over and steps < 100:
        game.apply(agent.choose(game.public_view()))
        game.assert_tile_invariant()
        steps += 1
    assert game.over
    assert game.end_reason in ("playout", "six_zeros")

    fresh = Game.new(WORDS, seed=11)
    view = fresh.public_view()
    first = SearchAgent(seed=5, candidates=2, trials=2).choose(view)
    second = SearchAgent(seed=5, candidates=2, trials=2).choose(view)
    assert first.placement_key() == second.placement_key()
    assert first.kind == "play" or first.kind in ("pass", "exchange")
