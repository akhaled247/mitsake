"""NWL23 klv2 must be loaded in Rust before rollout uses placeholder TILE_LEAVE."""

from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.klv2_reader import (
    configured_klv2_path,
    klv2_leave,
    lexicon_uses_klv2,
)
from scrabble_engine import native_bridge
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")


def _skip_without_klv2() -> None:
    if not configured_klv2_path().is_file():
        pytest.skip("configured NWL23.klv2 table is not available locally")


def test_lexicon_uses_klv2():
    _skip_without_klv2()
    assert lexicon_uses_klv2("nwl23")
    assert not lexicon_uses_klv2("enable1")


def test_klv2_leave_matches_evaluate():
    _skip_without_klv2()
    letters = ["A", "E"]
    assert klv2_leave(letters, lexicon_name="nwl23") == leave_value(letters, lexicon_name="nwl23")


def test_rust_klv2_loads_with_nwl23_lexicon():
    _skip_without_klv2()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    import scrabble_native

    assert scrabble_native.nwl23_klv2_loaded()


def test_rust_klv2_leave_matches_python_samples():
    _skip_without_klv2()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    import scrabble_native

    racks = [["A", "E"], ["Q", "?"], ["R", "S", "T"], ["?", "A", "E"], ["S", "Z", "?"]]
    for rack in racks:
        py_val = klv2_leave(rack, lexicon_name="nwl23")
        assert py_val is not None
        rust_val = scrabble_native.nwl23_macondo_leave(rack)
        assert rust_val is not None
        assert rust_val == pytest.approx(py_val, rel=0, abs=1e-4)


def test_enable_lexicon_clears_rust_klv2():
    _skip_without_klv2()
    import scrabble_native
    from scrabble_engine.lexicon import Lexicon

    nwl = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(nwl)
    assert scrabble_native.nwl23_klv2_loaded()
    tiny = Lexicon(["AT", "TA"], name="enable1")
    _ensure_trie(tiny)
    assert not scrabble_native.nwl23_klv2_loaded()


def test_nwl23_search_primes_klv2_before_first_rust_choose(monkeypatch):
    _skip_without_klv2()
    import scrabble_native

    native_bridge._TRIE_KEY = None
    if hasattr(scrabble_native, "clear_nwl23_klv2"):
        scrabble_native.clear_nwl23_klv2()
    assert not scrabble_native.nwl23_klv2_loaded()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = PublicView(
        board=Board(),
        rack=tuple(Tile(ch) for ch in "AEINRST"),
        unseen=Counter({"E": 5, "S": 3, "O": 2, "L": 2, "D": 2}),
        opponent_rack_size=7,
        bag_count=86,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    SearchAgent(seed=1, exact_endgame=False).choose(view)
    assert scrabble_native.nwl23_klv2_loaded()


def test_nwl23_rust_search_ensures_trie_once_per_decision(monkeypatch):
    _skip_without_klv2()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = PublicView(
        board=Board(),
        rack=tuple(Tile(ch) for ch in "AEINRST"),
        unseen=Counter({"E": 5, "S": 3, "O": 2, "L": 2, "D": 2}),
        opponent_rack_size=7,
        bag_count=86,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    calls = []
    ensure_trie = native_bridge._ensure_trie

    def counted_ensure(current_lexicon):
        calls.append(current_lexicon)
        return ensure_trie(current_lexicon)

    monkeypatch.setattr(native_bridge, "_ensure_trie", counted_ensure)
    for rollout_depth in (1, 2):
        calls.clear()
        SearchAgent(
            seed=1,
            candidates=6,
            trials=1,
            exact_endgame=False,
            rollout_depth=rollout_depth,
            rollout_depth_ms_cap=1000.0,
        ).choose(view)
        assert calls == [lexicon]


def test_nwl23_search_matches_python_rollout_under_rust_engine(monkeypatch):
    _skip_without_klv2()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    view = PublicView(
        board=Board(),
        rack=tuple(Tile(ch) for ch in "AEINRST"),
        unseen=Counter({"E": 5, "S": 3, "O": 2, "L": 2, "D": 2}),
        opponent_rack_size=7,
        bag_count=86,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    kwargs = {"seed": 20262481, "candidates": 6, "trials": 4, "exact_endgame": False}
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = SearchAgent(**kwargs).choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = SearchAgent(**kwargs).choose(view)
    assert py_move.placement_key() == rust_move.placement_key()
