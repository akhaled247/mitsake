import math
import random
from collections import Counter

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.tiles import Tile

from scripts.m663_tv_robust_legal_state import (
    _bootstrap_ci,
    _move_id,
    _reply_policy_scores,
    _root_candidates,
    _sample_rack,
)


def test_root_candidate_pool_is_unique_and_legal():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=66390101)
    view = game.public_view()
    legal = native_list_plays(view.board, view.rack, lex)
    candidates = _root_candidates(legal, view.board, view.rack, lex.name)

    assert 1 <= len(candidates) <= 12
    assert len({_move_id(move) for move in candidates}) == len(candidates)
    assert {_move_id(move) for move in candidates} <= {_move_id(move) for move in legal}


def test_opponent_rack_sampling_respects_public_multiset():
    unseen = Counter({"A": 3, "B": 2, "?": 1})

    rack = _sample_rack(unseen, 5, random.Random(66390102))

    assert len(rack) == 5
    sampled = Counter(tile.token() for tile in rack)
    assert all(sampled[token] <= unseen[token] for token in sampled)


def test_reply_policy_values_are_finite_on_legal_opening_replies():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=66390103)
    view = game.public_view()
    rack = tuple(Tile(token) for token in "AEINRST")

    scores = _reply_policy_scores(view.board, rack, lex)

    assert len(scores) == 3
    assert all(math.isfinite(score) for score in scores)
    assert scores[0] > 0.0


def test_cluster_bootstrap_is_deterministic_and_finite():
    first = _bootstrap_ci([1.0, 2.0, 4.0])
    second = _bootstrap_ci([1.0, 2.0, 4.0])

    assert first == second
    assert all(math.isfinite(value) for value in first)
