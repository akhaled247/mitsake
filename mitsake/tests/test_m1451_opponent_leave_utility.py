"""M1451 opt-in opponent-leave rollout utility and fixed accelerator tests."""
from __future__ import annotations

from collections import Counter

import pytest

import scrabble_engine.agents as agents_mod
from scrabble_engine.agents import (
    GreedyAgent,
    SearchAgent,
    _rank_search_candidates,
    _rollout_trial_value,
    _utility_formula,
)
from scrabble_engine.board import Board
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.m1451_opponent_leave import (
    install_fast_opponent_leave,
    restore_original_opponent_leave,
)
from scrabble_engine.moves import generate_plays, generate_plays_best, notation
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_list_plays,
    native_rank_search_candidates,
)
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
    with pytest.raises(ValueError):
        SearchAgent(
            candidates=6,
            trials=4,
            rollout_depth=2,
            rollout_utility="legacy_minus_opponent_leave",
        )


def test_opponent_leave_utility_no_reply_explicit_table_values():
    lex = Lexicon(["AT", "TA"])
    view = PublicView(
        board=Board(), rack=(Tile("A"), Tile("T")), unseen=Counter({"Q": 1}),
        opponent_rack_size=1, bag_count=0, scores=(0, 0), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    move = generate_plays(view.board, view.rack, lex)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    value = _rollout_trial_value(
        view, move, after, [Tile("Q")],
        reply_eval="max_score",
        rollout_utility="legacy_minus_opponent_leave",
        stats=SearchStats(),
    )
    # Q fallback leave: -3.0 face value plus -5.0 no-U penalty = -8.0.
    assert value == pytest.approx(move.score + 8.0)


def test_opponent_leave_utility_no_reply_blank_explicit_table_value():
    lex = Lexicon(["CAT"])
    view = PublicView(
        board=Board(), rack=(Tile("C"), Tile("A"), Tile("T")),
        unseen=Counter({"?": 1}),
        opponent_rack_size=1, bag_count=0, scores=(0, 0), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    move = generate_plays(view.board, view.rack, lex)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    opponent = [Tile("?", True)]
    assert generate_plays_best(after, opponent, lex).best is None
    value = _rollout_trial_value(
        view, move, after, opponent,
        reply_eval="max_score",
        rollout_utility="legacy_minus_opponent_leave",
        stats=SearchStats(),
    )
    # Blank leave fallback value is 18.0; root move leaves no tiles.
    assert value == pytest.approx(move.score - 18.0)


def test_opponent_leave_utility_reply_present_matches_independent_oracle():
    lex = Lexicon(["AT", "TA"])
    view = PublicView(
        board=Board(), rack=(Tile("A"), Tile("T")), unseen=Counter({"C": 1, "A": 1, "T": 1}),
        opponent_rack_size=3, bag_count=0, scores=(10, 5), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    move = generate_plays(view.board, view.rack, lex)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    opponent = [Tile("C"), Tile("A"), Tile("T")]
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
    assert value == pytest.approx(move.score - reply.score + our_leave - opp_leave)
    assert stats.opponent_reply_generations == 1


def test_native_ranking_matches_original_python_tie_heavy_ranking():
    pytest.importorskip("scrabble_native")
    lex = Lexicon(["AT", "TA"])
    _ensure_trie(lex)
    view = PublicView(
        board=Board(), rack=(Tile("A"), Tile("T")), unseen=Counter({"A": 1}),
        opponent_rack_size=1, bag_count=0, scores=(0, 0), player=0,
        lexicon=lex, endgame_mode="wespa_double", consecutive_zeros=0,
    )
    plays = native_list_plays(view.board, view.rack, lex)
    original = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
    native = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    assert [m.placement_key() for m in original] == [m.placement_key() for m in native]
    assert [m.score for m in original] == [m.score for m in native]


def test_fixed_fixture_patch_preserves_legacy_and_candidate_and_restores():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    # Seed 14 retains mechanism activation under canonical unseen ordering.
    game = Game.new(lexicon, seed=14)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    view = game.public_view()
    legacy_native = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy",
    )
    expected_legacy = legacy_native.choose(view)
    unpatched_candidate = SearchAgent(
        seed=61, candidates=6, trials=4, rollout_depth=1,
        rollout_utility="legacy_minus_opponent_leave",
    )
    expected_candidate = unpatched_candidate.choose(view)
    original_generate = agents_mod.generate_plays
    original_rank = agents_mod._rank_search_candidates
    try:
        install_fast_opponent_leave()
        install_fast_opponent_leave()
        assert agents_mod.generate_plays is not original_generate
        assert agents_mod._rank_search_candidates is not original_rank
        patched_candidate = SearchAgent(
            seed=61, candidates=6, trials=4, rollout_depth=1,
            rollout_utility="legacy_minus_opponent_leave",
        ).choose(view)
        # Force Python path via decision_trace so plugin actually governs legacy ranking.
        python_legacy_agent = SearchAgent(
            seed=61, candidates=6, trials=4, rollout_depth=1,
            rollout_utility="legacy", decision_trace=True,
        )
        python_legacy = python_legacy_agent.choose(view)
        native_control = SearchAgent(
            seed=61, candidates=6, trials=4, rollout_depth=1,
            rollout_utility="legacy",
        )
        expected_moves = native_control.choose(view)
    finally:
        restore_original_opponent_leave()
        restore_original_opponent_leave()
    assert agents_mod.generate_plays is original_generate
    assert agents_mod._rank_search_candidates is original_rank
    assert notation(view.board, expected_legacy) == "12C JOKE 34"
    assert notation(view.board, expected_moves) == "12C JOKE 34"
    assert notation(view.board, python_legacy) == notation(view.board, expected_moves)
    assert notation(view.board, patched_candidate) == notation(view.board, expected_candidate)
    assert notation(view.board, patched_candidate) == "12C KOJI 34"
    assert notation(view.board, patched_candidate) != notation(view.board, expected_moves)
