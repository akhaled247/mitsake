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
    with pytest.raises(ValueError):
        SearchAgent(exact_endgame_anytime_win_certificate_ms=100)
    with pytest.raises(ValueError):
        SearchAgent(
            exact_endgame_anytime_tiles=8,
            exact_endgame_anytime_win_certificate_ms=-1,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            exact_endgame_anytime_tiles=8,
            exact_endgame_anytime_win_certificate_ms=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            exact_endgame_anytime_tiles=8,
            exact_endgame_anytime_win_certificate_ms=10001,
        )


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


def test_anytime_win_certificate_fallback_overrides_only_on_complete_win(monkeypatch):
    monkeypatch.setattr(agents_module, "rust_engine_enabled", lambda: True)
    game = _anytime_position()
    view = game.public_view()
    legal = generate_plays(view.board, view.rack, view.lexicon)
    assert len(legal) >= 2
    certified = legal[-1]
    incumbent = legal[0]
    spread_calls = {}
    cert_calls = {}

    def spread_incomplete(_game, **kwargs):
        spread_calls.update(kwargs)
        return EndgameResult(score_diff=0, move=pass_move(), nodes=5, exact=False), False, 10.0

    def cert_win(_game, **kwargs):
        cert_calls.update(kwargs)
        return (1, certified, True, 17, 12.3)

    monkeypatch.setattr(native_bridge, "native_solve_exact_fast_bounded", spread_incomplete)
    monkeypatch.setattr(
        native_bridge, "native_solve_endgame_outcome_bounded", cert_win
    )
    agent = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
        exact_endgame_anytime_win_certificate_ms=400,
        total_decision_deadline_ms=1500.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    move = agent.choose(view)
    assert move.placement_key() == certified.placement_key()
    assert 0 < spread_calls["time_budget_ms"] <= 1500 - 400
    assert cert_calls["max_rack_tiles"] == 8
    assert cert_calls["root_player"] == view.player
    assert 0 < cert_calls["time_budget_ms"] <= 400
    stats = agent.last_stats
    assert stats.exact_solves == 0
    assert stats.exact_endgame_fallback is False
    assert stats.exact_win_certificate_attempted is True
    assert stats.exact_win_certificate_completed is True
    assert stats.exact_win_certificate_nodes == 17
    assert stats.decision_deadline_overrun_ms == 0.0
    assert agent.cumulative_exact_endgame_win_certificate_attempts == 1
    assert agent.cumulative_exact_endgame_win_certificate_solves == 1
    assert agent.cumulative_exact_endgame_win_certificate_nodes == 17

    # A complete draw certificate is not a win override: incumbent is kept.
    def spread_incomplete_again(_game, **kwargs):
        return EndgameResult(score_diff=0, move=pass_move(), nodes=5, exact=False), False, 10.0

    def cert_draw(_game, **kwargs):
        cert_calls.clear()
        cert_calls.update(kwargs)
        return (0, certified, True, 9, 1.0)

    monkeypatch.setattr(native_bridge, "native_solve_exact_fast_bounded", spread_incomplete_again)
    monkeypatch.setattr(
        native_bridge, "native_solve_endgame_outcome_bounded", cert_draw
    )
    control = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
    )
    incumbent_move = control.choose(view)
    agent_draw = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
        exact_endgame_anytime_win_certificate_ms=400,
        total_decision_deadline_ms=1500.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    draw_move = agent_draw.choose(view)
    assert draw_move.kind == incumbent_move.kind
    if draw_move.kind == "play":
        assert draw_move.placement_key() == incumbent_move.placement_key()
    assert agent_draw.last_stats.exact_win_certificate_attempted is True
    assert agent_draw.last_stats.exact_win_certificate_completed is False
    assert agent_draw.last_stats.exact_endgame_fallback is True

    # Spread completion uses the optimal spread move and skips the certificate.
    spread_moves = {}

    def spread_complete(_game, **kwargs):
        spread_moves.update(kwargs)
        return EndgameResult(score_diff=7, move=incumbent, nodes=11, exact=True), True, 2.0

    def cert_forbidden(_game, **kwargs):
        raise AssertionError("win certificate should not run after spread completion")

    monkeypatch.setattr(native_bridge, "native_solve_exact_fast_bounded", spread_complete)
    monkeypatch.setattr(
        native_bridge, "native_solve_endgame_outcome_bounded", cert_forbidden
    )
    agent_spread = SearchAgent(
        seed=3,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        exact_endgame_anytime_tiles=8,
        exact_endgame_anytime_win_certificate_ms=400,
        total_decision_deadline_ms=1500.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    spread_move = agent_spread.choose(view)
    assert spread_move.placement_key() == incumbent.placement_key()
    assert 0 < spread_moves["time_budget_ms"] <= 1500 - 400
    assert agent_spread.last_stats.exact_win_certificate_attempted is False
    assert agent_spread.last_stats.exact_endgame_fallback is False
    assert agent_spread.cumulative_exact_endgame_win_certificate_attempts == 0
