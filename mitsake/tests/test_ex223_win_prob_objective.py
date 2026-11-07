"""EX-223: depth-2 trials can be ranked by a fixed normal win probability."""

from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from scrabble_engine.search_stats import SearchStats


def test_win_prob_objective_rejects_incompatible_allocators():
    with pytest.raises(ValueError, match="incompatible"):
        SearchAgent(
            seed=1,
            rollout_depth=2,
            depth2_objective="win_prob",
            depth2_stop99=True,
        )


def test_rust_depth2_accepts_win_prob_objective():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    view = PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=(40, 180),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=1,
        rollout_depth=2,
        exact_endgame=False,
        depth2_objective="win_prob",
    )
    assert native_search_choose_depth2(view, agent) is not None


def test_empirical_win_prob_requires_uniform_depth2_trials():
    with pytest.raises(ValueError, match="uniform independent trial allocation"):
        SearchAgent(
            seed=1,
            rollout_depth=2,
            depth2_objective="empirical_win_prob",
            depth2_stop99=True,
        )


def test_rust_depth2_accepts_empirical_win_prob_objective():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    view = PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=(40, 180),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        depth2_objective="empirical_win_prob",
    )
    assert native_search_choose_depth2(view, agent) is not None


def test_empirical_wdl_accepts_board_bingo_post_stratification(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game_lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    view = PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=(40, 180),
        player=0,
        lexicon=game_lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    agent = SearchAgent(
        seed=276,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=60000,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        depth2_rack_sampling="board_bingo_stratified",
        depth2_objective="empirical_win_prob",
    )
    from scrabble_engine.native_bridge import native_search_choose_depth2

    assert native_search_choose_depth2(view, agent) is not None


def test_empirical_wdl_board_bingo_stratification_rejects_parallel_rollouts():
    with pytest.raises(ValueError, match="EX-182"):
        SearchAgent(
            seed=276,
            candidates=12,
            trials=64,
            rollout_depth=2,
            candidate_pool="equity_score_union",
            depth2_rack_sampling="board_bingo_stratified",
            depth2_objective="empirical_win_prob",
            search_parallel_rollouts=True,
        )


def test_cvar25_requires_enough_trials():
    with pytest.raises(ValueError, match="at least 16 trials"):
        SearchAgent(seed=1, rollout_depth=2, trials=8, depth2_objective="cvar25")


def test_rust_depth2_cvar25_wires_diagnostics():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    view = PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=(40, 180),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=32,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        depth2_objective="cvar25",
    )
    stats = SearchStats()
    assert native_search_choose_depth2(view, agent, stats=stats) is not None
    assert stats.cvar_active or stats.cvar_mean_fallback
