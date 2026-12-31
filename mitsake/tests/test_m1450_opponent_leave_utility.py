"""M1450 opt-in rollout utility that charges the opponent's retained leave."""
from __future__ import annotations

import random
from collections import Counter

import pytest

from scrabble_engine.agents import (
    GreedyAgent,
    SearchAgent,
    _rollout_trial_value,
    _utility_formula,
)
from scrabble_engine.board import Board
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, generate_plays_best, notation
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile


def test_opponent_leave_utility_is_opt_in_and_depth1_only():
    assert SearchAgent().rollout_utility == "legacy"
    agent = SearchAgent(
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_utility="legacy_minus_opponent_leave",
    )
    assert agent.rollout_utility == "legacy_minus_opponent_leave"
    assert agent._rust_rollout_eligible() is False
    assert _utility_formula("max_score", agent.rollout_utility) == (
        "score - reply_score + our_leave - opponent_leave"
    )
    with pytest.raises(ValueError, match="depth-2 rollout requires legacy utility"):
        SearchAgent(
            candidates=6,
            trials=4,
            rollout_depth=2,
            rollout_utility="legacy_minus_opponent_leave",
        )


def test_opponent_leave_utility_formula_matches_independent_oracle():
    lex = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT"])
    rack = tuple(Tile(token) for token in "ATE")
    opponent = [Tile("C"), Tile("A"), Tile("T")]
    view = PublicView(
        board=Board(), rack=rack, unseen=Counter("CAT"),
        opponent_rack_size=3, bag_count=0, scores=(10, 5), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    plays = generate_plays(view.board, view.rack, lex)
    move = plays[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(
            placement.row,
            placement.col,
            Tile(placement.letter, placement.is_blank),
        )
    stats = SearchStats()
    value = _rollout_trial_value(
        view, move, after, opponent,
        reply_eval="max_score",
        rollout_utility="legacy_minus_opponent_leave",
        stats=stats,
    )
    reply = generate_plays_best(after, opponent, lex).best
    assert reply is not None
    our_leave = leave_value(
        remaining_letters(view.rack, move.placements), lexicon_name=lex.name
    )
    opp_leave = leave_value(
        remaining_letters(opponent, reply.placements), lexicon_name=lex.name
    )
    legacy = move.score - reply.score + our_leave
    assert value == pytest.approx(legacy - opp_leave)
    assert stats.opponent_reply_generations == 1


def test_opponent_leave_utility_no_reply_charges_full_opponent_leave():
    lex = Lexicon(["AT", "TA"])
    view = PublicView(
        board=Board(), rack=(Tile("A"), Tile("T")), unseen=Counter({"Z": 3}),
        opponent_rack_size=3, bag_count=0, scores=(0, 0), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    moves = generate_plays(view.board, view.rack, lex)
    move = moves[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(
            placement.row,
            placement.col,
            Tile(placement.letter, placement.is_blank),
        )
    opponent = [Tile("Z"), Tile("Z"), Tile("Z")]
    assert generate_plays_best(after, opponent, lex).best is None
    stats = SearchStats()
    value = _rollout_trial_value(
        view, move, after, opponent,
        reply_eval="max_score",
        rollout_utility="legacy_minus_opponent_leave",
        stats=stats,
    )
    our_leave = leave_value(
        remaining_letters(view.rack, move.placements), lexicon_name=lex.name
    )
    opp_leave = leave_value(["Z", "Z", "Z"], lexicon_name=lex.name)
    assert value == pytest.approx(move.score + our_leave - opp_leave)
    assert stats.opponent_reply_max_score_calls == 1


def test_opponent_leave_utility_changes_root_choice_on_fixed_fixture():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    # Seed 14 retains mechanism activation under canonical unseen ordering.
    game = Game.new(lexicon, seed=14)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    view = game.public_view()
    assert view.bag_count == 70 and view.opponent_rack_size == 7
    assert view.scores == (52, 80) and view.player == 1
    legacy = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy",
    )
    candidate = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy_minus_opponent_leave",
    )
    legacy_move = legacy.choose(view)
    candidate_move = candidate.choose(view)
    assert notation(view.board, legacy_move) == "12C JOKE 34"
    assert notation(view.board, candidate_move) == "12C KOJI 34"
    assert notation(view.board, legacy_move) != notation(view.board, candidate_move)
    # Determinism from a fresh identical agent.
    repeat = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy_minus_opponent_leave",
    ).choose(view)
    assert notation(view.board, repeat) == notation(view.board, candidate_move)


def test_fast_runtime_patch_preserves_legacy_and_candidate_actions():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.m1450_opponent_leave import (
        install_fast_opponent_leave,
        restore_original_opponent_leave,
    )

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=14)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    view = game.public_view()
    legacy = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy",
    )
    expected_legacy = legacy.choose(view)
    try:
        install_fast_opponent_leave()
        install_fast_opponent_leave()
        fast_legacy = SearchAgent(
            seed=61, candidates=6, trials=4, rollout_depth=1,
            rollout_utility="legacy",
        ).choose(view)
        fast_candidate = SearchAgent(
            seed=61, candidates=6, trials=4, rollout_depth=1,
            rollout_utility="legacy_minus_opponent_leave",
        ).choose(view)
    finally:
        restore_original_opponent_leave()
    assert notation(view.board, fast_legacy) == notation(view.board, expected_legacy)
    assert notation(view.board, fast_legacy) == "12C JOKE 34"
    assert notation(view.board, fast_candidate) == "12C KOJI 34"

