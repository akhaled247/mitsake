"""Compact fast exact endgame solver parity and anytime SearchAgent option."""
from __future__ import annotations

import pytest

from scrabble_engine import agents as agents_module
from scrabble_engine import native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import EndgameResult
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.tiles import Tile
from test_endgame_oracle import finished_game

pytest.importorskip("scrabble_native")

WORDS = Lexicon(
    ["AA", "AS", "AT", "TA", "SA", "ART", "RAT", "TAR", "STAR", "RATS", "ARTS",
     "CAT", "CATS", "SAT", "ACT", "SATE", "TEAS", "SEAT", "EAST"]
)


def _small_position():
    return finished_game(
        WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S"), Tile("R")], [Tile("A"), Tile("S")]],
        (10, 5),
        0,
    )


def _anytime_position():
    return finished_game(
        WORDS,
        [(7, 7, "A")],
        [[Tile("S"), Tile("R")], [Tile("A"), Tile("S"), Tile("T"), Tile("E"), Tile("E")]],
        (12, 9),
        0,
    )


def test_fast_bounded_matches_legacy_on_small_position():
    game = _small_position()
    view = game.public_view()
    legacy, legacy_complete, _ = native_bridge.native_solve_exact_bounded(
        game, time_budget_ms=5000, root_player=view.player, max_rack_tiles=6, root_order=0
    )
    fast, fast_complete, _ = native_bridge.native_solve_exact_fast_bounded(
        game, time_budget_ms=5000, root_player=view.player, max_rack_tiles=6, root_order=0
    )
    assert legacy_complete is True
    assert fast_complete is True
    assert fast.score_diff == legacy.score_diff
    assert fast.move is not None and legacy.move is not None
    assert fast.move.kind == legacy.move.kind
    if fast.move.kind == "play":
        assert fast.move.placement_key() == legacy.move.placement_key()


def test_fast_bounded_pass_only_position_matches_legacy():
    game = finished_game(
        Lexicon([]), [], [[Tile("E")] * 4, [Tile("R")] * 4], (12, 9), 0
    )
    view = game.public_view()
    legacy, legacy_complete, _ = native_bridge.native_solve_exact_bounded(
        game, time_budget_ms=5000, root_player=view.player, max_rack_tiles=10, root_order=0
    )
    fast, fast_complete, _ = native_bridge.native_solve_exact_fast_bounded(
        game, time_budget_ms=5000, root_player=view.player, max_rack_tiles=10, root_order=0
    )
    assert legacy_complete is True and fast_complete is True
    assert fast.score_diff == legacy.score_diff
    assert fast.move is not None and fast.move.kind == "pass"


def test_anytime_option_validation():
    with pytest.raises(ValueError):
        SearchAgent(exact_endgame_anytime_tiles=15)
    with pytest.raises(ValueError):
        SearchAgent(exact_endgame=False, exact_endgame_anytime_tiles=8)
    with pytest.raises(ValueError):
        SearchAgent(exact_endgame_anytime_tiles=-1)


def test_anytime_exact_override_and_incomplete_fallback(monkeypatch):
    monkeypatch.setattr(agents_module, "rust_engine_enabled", lambda: True)
    game = _anytime_position()
    view = game.public_view()
    assert view.bag_count == 0
    assert len(view.rack) + view.opponent_rack_size == 7
    legal = generate_plays(view.board, view.rack, view.lexicon)
    assert legal
    chosen = legal[0]
    calls = {}

    def override(_game, **kwargs):
        calls.update(kwargs)
        return EndgameResult(score_diff=7, move=chosen, nodes=11, exact=True), True, 1.0

    monkeypatch.setattr(native_bridge, "native_solve_exact_fast_bounded", override)
    # The Rust import happens inside _choose_impl through native_bridge.
    agent = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
        total_decision_deadline_ms=1500.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    move = agent.choose(view)
    assert move.kind == "play"
    assert move.placement_key() == chosen.placement_key()
    assert calls["max_rack_tiles"] == 8
    assert calls["root_player"] == view.player
    assert 0 <= calls["time_budget_ms"] <= 1500
    assert agent.last_stats.exact_solves == 1

    def incomplete(_game, **kwargs):
        return EndgameResult(score_diff=0, move=pass_move(), nodes=5, exact=False), False, 1.0

    monkeypatch.setattr(native_bridge, "native_solve_exact_fast_bounded", incomplete)
    agent2 = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
        total_decision_deadline_ms=1500.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    fallback_move = agent2.choose(view)
    assert fallback_move.kind == "play"
    assert agent2.last_stats.exact_endgame_fallback is True
