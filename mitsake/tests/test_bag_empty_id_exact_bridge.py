from __future__ import annotations

import inspect
import sys
from types import SimpleNamespace

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine import native_bridge as native_bridge_mod
from scrabble_engine.native_bridge import (
    BAG_EMPTY_ID_EXACT_DEADLINE_MS,
    bag_empty_id_exact_public_eligible,
    native_solve_bag_empty_id_exact,
    pack_board_cells,
)
from tests.test_endgame import WORDS, _game_with_tiles, _hook_cats_position
from scrabble_engine.tiles import Tile


def _hook_cats_native_empty_bag() -> object:
    """Empty-bag CATS hook with both physical blanks in racks (native pack-safe)."""
    game = _game_with_tiles(
        WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [
            [Tile("S")],
            [
                Tile("E"),
                Tile("E"),
                Tile("E"),
                Tile("?", True),
                Tile("?", True),
            ],
        ],
    )
    assert game.bag == []
    assert not game.over
    game.assert_tile_invariant()
    pack_board_cells(game.board)
    return game


def test_search_agent_does_not_dispatch_bag_empty_id_exact() -> None:
    source = inspect.getsource(SearchAgent.choose)
    assert "native_solve_bag_empty_id_exact" not in source
    assert "solve_bag_empty_id_exact_endgame" not in source
    assert "bag_empty_id_exact" not in inspect.getsource(SearchAgent.__init__)


def test_public_eligibility_uses_known_rack_sizes_and_empty_bag_only() -> None:
    game = _hook_cats_position()
    assert bag_empty_id_exact_public_eligible(game)
    assert len(game.racks[0]) + len(game.racks[1]) == 6
    wide = _game_with_tiles(
        WORDS,
        [(7, 7, "A")],
        [[Tile("E")] * 7, [Tile("A")] * 7],
    )
    assert bag_empty_id_exact_public_eligible(wide)
    wide.bag = [Tile("A")]
    wide.over = False
    assert not bag_empty_id_exact_public_eligible(wide)


def test_python_bridge_rejects_nonempty_bag_before_native() -> None:
    game = _hook_cats_position()
    game.bag = [Tile("A")]
    with pytest.raises(ValueError, match="empty bag"):
        native_solve_bag_empty_id_exact(game)


def test_python_bridge_hook_when_native_binding_present() -> None:
    pytest.importorskip("scrabble_native")
    import scrabble_native

    if not hasattr(scrabble_native, "solve_bag_empty_id_exact_endgame"):
        pytest.skip("isolated cargo build is not installed into mitsake/.venv")
    game = _hook_cats_native_empty_bag()
    result, stats = native_solve_bag_empty_id_exact(game)
    assert stats["deadline_ms"] == BAG_EMPTY_ID_EXACT_DEADLINE_MS == 5000
    assert result.move is not None
    assert result.move.kind in {"play", "pass"}
    assert result.exact is False
    assert stats["stop_reason"] in {
        "none",
        "consecutive_pv",
        "sure_win_out",
        "deadline",
    }
    assert stats["ply_cap"] == 5
    if stats["complete"]:
        assert not stats["fallback"]
        assert stats["stop_reason"] in {"none", "consecutive_pv", "sure_win_out"}
        assert result.move.main_word == "CATS"
        assert result.score_diff > 0
    elif stats["fallback"]:
        assert not stats["complete"]
        assert stats["stop_reason"] == "deadline"
        assert stats["completed_depth"] == 0
    else:
        assert not stats["complete"]
        assert stats["stop_reason"] == "deadline"
        assert stats["completed_depth"] >= 2


def _id_native_payload(
    *,
    complete: bool,
    fallback: bool,
    stop_reason: str,
    completed_depth: int,
) -> tuple:
    return (
        9,
        4,
        None,
        True,
        complete,
        fallback,
        3.0,
        completed_depth,
        1,
        0,
        stop_reason,
        5,
    )


def _run_bridged_id(monkeypatch, payload: tuple):
    fake_native = SimpleNamespace(
        solve_bag_empty_id_exact_endgame=lambda *args, **kwargs: payload,
    )
    monkeypatch.setitem(sys.modules, "scrabble_native", fake_native)
    monkeypatch.setattr(native_bridge_mod, "_ensure_trie", lambda lexicon: None)
    monkeypatch.setattr(
        native_bridge_mod,
        "pack_board_cells",
        lambda board: b"\x00" * 225,
    )
    game = _hook_cats_position()
    return native_solve_bag_empty_id_exact(game)


def test_bridge_always_marks_id_result_inexact() -> None:
    source = inspect.getsource(native_solve_bag_empty_id_exact)
    assert "exact=False" in source
    assert "exact=complete" not in source


def test_bridge_normal_stop_is_complete_not_exact(monkeypatch) -> None:
    result, stats = _run_bridged_id(
        monkeypatch,
        _id_native_payload(
            complete=True,
            fallback=False,
            stop_reason="none",
            completed_depth=5,
        ),
    )
    assert result.exact is False
    assert stats["complete"] is True
    assert stats["fallback"] is False
    assert result.move is not None
    assert result.move.kind == "pass"


def test_bridge_deadline_after_completed_iteration_keeps_incumbent(monkeypatch) -> None:
    result, stats = _run_bridged_id(
        monkeypatch,
        _id_native_payload(
            complete=False,
            fallback=False,
            stop_reason="deadline",
            completed_depth=2,
        ),
    )
    assert result.exact is False
    assert stats["complete"] is False
    assert stats["fallback"] is False
    assert result.move is not None
    assert result.move.kind == "pass"


def test_bridge_deadline_without_iteration_uses_fallback_incumbent(monkeypatch) -> None:
    result, stats = _run_bridged_id(
        monkeypatch,
        _id_native_payload(
            complete=False,
            fallback=True,
            stop_reason="deadline",
            completed_depth=0,
        ),
    )
    assert result.exact is False
    assert stats["complete"] is False
    assert stats["fallback"] is True
    assert result.move is not None
    assert result.move.kind == "pass"
