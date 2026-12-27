"""KLV2 path selection using a synthetic, asset-free table."""

import os
import struct

import pytest

from scrabble_engine.klv2_reader import (
    ensure_rust_klv2,
    klv2_leave,
    lexicon_uses_klv2,
)


def _write_one_word_klv2(path, leave_value=42.25):
    # Tiny DAWG containing only machine-letter A, with an arbitrary test value.
    nodes = [2, 0x00400000, (1 << 24) | 0x00800000 | 0x00400000]
    payload = struct.pack("<I", len(nodes))
    payload += struct.pack(f"<{len(nodes)}I", *nodes)
    payload += struct.pack("<I", 1)
    payload += struct.pack("<f", leave_value)
    path.write_bytes(payload)


def test_explicit_local_klv2_path_loads_synthetic_leave_table(tmp_path, monkeypatch):
    table = tmp_path / "authorized-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))

    assert lexicon_uses_klv2("nwl23")
    assert klv2_leave(["A"], lexicon_name="nwl23") == 42.25
    assert klv2_leave(["B"], lexicon_name="nwl23") is None


def test_klv2_missing_entry_is_none_but_genuine_zero_is_preserved(tmp_path, monkeypatch):
    table = tmp_path / "zero-local-table.klv2"
    _write_one_word_klv2(table, 0.0)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))

    assert klv2_leave(["A"], lexicon_name="nwl23") == 0.0
    assert klv2_leave(["B"], lexicon_name="nwl23") is None


def test_python_leave_lookup_stats_configured_table_once(tmp_path, monkeypatch):
    from pathlib import Path

    import scrabble_engine.klv2_reader as reader

    table = tmp_path / "python-leave-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    assert reader._default_klv2() is not None
    target = table.resolve()
    calls = 0
    original_stat = Path.stat

    def counting_stat(path, *args, **kwargs):
        nonlocal calls
        if path == target:
            calls += 1
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", counting_stat)
    assert klv2_leave(["A"], lexicon_name="nwl23") == 42.25
    assert calls == 1


def test_nwl23_equity_uses_one_table_probe_for_leave_and_exposure(
    tmp_path, monkeypatch
):
    from pathlib import Path

    import scrabble_engine.klv2_reader as reader
    from scrabble_engine.board import Board
    from scrabble_engine.evaluate import equity
    from scrabble_engine.moves import Move
    from scrabble_engine.tiles import Tile

    table = tmp_path / "equity-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    assert reader._default_klv2() is not None
    target = table.resolve()
    calls = 0
    original_stat = Path.stat

    def counting_stat(path, *args, **kwargs):
        nonlocal calls
        if path == target:
            calls += 1
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", counting_stat)
    score = equity(
        Board(), [Tile("A")], Move("play", score=3), lexicon_name="nwl23"
    )

    assert score == 45.25
    assert calls == 1


def test_missing_klv2_leave_uses_heuristic_exposure_parity_with_native(tmp_path, monkeypatch):
    from scrabble_engine.board import Board
    from scrabble_engine.evaluate import equity
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import Move
    from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells
    from scrabble_engine.rules import Placement
    from scrabble_engine.tiles import Tile

    native = pytest.importorskip("scrabble_native")
    table = tmp_path / "missing-leave-local-table.klv2"
    _write_one_word_klv2(table)  # A is present; B is absent
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    board = Board()
    board.grid[0][2] = Tile("A")
    board.sync_placed_count()
    try:
        _ensure_trie(Lexicon(["AA", "BA"], name="nwl23"))
        move = Move(
            kind="play",
            score=2,
            placements=(Placement(0, 1, "A", False),),
            direction="H",
        )
        python_score = equity(board, [Tile("A"), Tile("B")], move, lexicon_name="nwl23")
        assert python_score == pytest.approx(-1.5)
        rack_counts = [0] * 27
        rack_counts[0] = 1
        rack_counts[1] = 1
        native_score = native.play_equity(
            pack_board_cells(board),
            rack_counts,
            [(0, 1, 0, False)],
            True,
        )
        assert native_score == pytest.approx(python_score)
    finally:
        native.clear_nwl23_klv2()


def test_genuine_zero_klv2_leave_preserves_table_semantics_both_backends(tmp_path, monkeypatch):
    from scrabble_engine.board import Board
    from scrabble_engine.evaluate import equity
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import Move
    from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells
    from scrabble_engine.rules import Placement
    from scrabble_engine.tiles import Tile

    native = pytest.importorskip("scrabble_native")
    table = tmp_path / "zero-leave-local-table.klv2"
    _write_one_word_klv2(table, 0.0)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    board = Board()
    board.grid[0][2] = Tile("A")
    board.sync_placed_count()
    try:
        _ensure_trie(Lexicon(["AA", "BA"], name="nwl23"))
        move = Move(
            kind="play",
            score=4,
            placements=(Placement(0, 1, "B", False),),
            direction="H",
        )
        python_score = equity(board, [Tile("A"), Tile("B")], move, lexicon_name="nwl23")
        assert python_score == pytest.approx(4.0)
        rack_counts = [0] * 27
        rack_counts[0] = 1
        rack_counts[1] = 1
        native_score = native.play_equity(
            pack_board_cells(board),
            rack_counts,
            [(0, 1, 1, False)],
            True,
        )
        assert native_score == pytest.approx(4.0)
        assert native_score == pytest.approx(python_score)
    finally:
        native.clear_nwl23_klv2()


def test_missing_explicit_klv2_path_keeps_existing_fallback_contract(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "MITSAKE_NWL23_KLV2_PATH", str(tmp_path / "missing-local-table.klv2")
    )

    assert not lexicon_uses_klv2("nwl23")
    assert klv2_leave(["A"], lexicon_name="nwl23") is None


def test_explicit_local_klv2_path_loads_the_same_native_table(tmp_path, monkeypatch):
    native = pytest.importorskip("scrabble_native")
    table = tmp_path / "authorized-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    try:
        assert ensure_rust_klv2("nwl23")
        assert native.nwl23_macondo_leave(["A"]) == 42.25
        assert native.nwl23_macondo_leave(["B"]) is None
        assert native.nwl23_macondo_leave([]) == 0.0
    finally:
        native.clear_nwl23_klv2()


def test_native_klv2_preserves_genuine_zero(tmp_path, monkeypatch):
    native = pytest.importorskip("scrabble_native")
    table = tmp_path / "zero-native-local-table.klv2"
    _write_one_word_klv2(table, 0.0)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    try:
        assert ensure_rust_klv2("nwl23")
        assert native.nwl23_macondo_leave(["A"]) == 0.0
        assert native.nwl23_macondo_leave(["B"]) is None
    finally:
        native.clear_nwl23_klv2()


def test_rust_table_load_is_reused_but_reloads_after_state_or_path_change(
    tmp_path, monkeypatch
):
    import sys

    class FakeNative:
        loaded = False
        init_calls = 0

        @classmethod
        def init_nwl23_klv2(cls, nodes, leaves):
            assert nodes and leaves == [42.25]
            cls.init_calls += 1
            cls.loaded = True

        @classmethod
        def nwl23_klv2_loaded(cls):
            return cls.loaded

    first = tmp_path / "first.klv2"
    _write_one_word_klv2(first)
    monkeypatch.setitem(sys.modules, "scrabble_native", FakeNative)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(first))

    assert ensure_rust_klv2("nwl23")
    assert ensure_rust_klv2("nwl23")
    assert FakeNative.init_calls == 1

    FakeNative.loaded = False
    assert ensure_rust_klv2("nwl23")
    assert FakeNative.init_calls == 2

    second = tmp_path / "second.klv2"
    _write_one_word_klv2(second)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(second))
    assert ensure_rust_klv2("nwl23")
    assert FakeNative.init_calls == 3


def test_same_path_table_update_reloads_python_and_native_tables(tmp_path, monkeypatch):
    import sys

    class FakeNative:
        loaded = False
        installed_values = []

        @classmethod
        def init_nwl23_klv2(cls, nodes, leaves):
            cls.installed_values.append(leaves[0])
            cls.loaded = True

        @classmethod
        def nwl23_klv2_loaded(cls):
            return cls.loaded

    table = tmp_path / "updated-in-place.klv2"
    _write_one_word_klv2(table, 42.25)
    monkeypatch.setitem(sys.modules, "scrabble_native", FakeNative)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))

    assert ensure_rust_klv2("nwl23")
    assert klv2_leave(["A"], lexicon_name="nwl23") == 42.25
    previous_stat = table.stat()

    _write_one_word_klv2(table, 17.5)
    os.utime(
        table,
        ns=(previous_stat.st_atime_ns, previous_stat.st_mtime_ns + 2_000_000_000),
    )
    updated_stat = table.stat()
    assert updated_stat.st_size == previous_stat.st_size
    assert updated_stat.st_mtime_ns != previous_stat.st_mtime_ns

    assert ensure_rust_klv2("nwl23")
    assert klv2_leave(["A"], lexicon_name="nwl23") == 17.5
    assert FakeNative.installed_values == [42.25, 17.5]


def test_native_cache_hit_stats_configured_table_once(tmp_path, monkeypatch):
    import sys
    from pathlib import Path

    class FakeNative:
        init_calls = 0

        @classmethod
        def init_nwl23_klv2(cls, nodes, leaves):
            cls.init_calls += 1

        @staticmethod
        def nwl23_klv2_loaded():
            return True

    table = tmp_path / "cached.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setitem(sys.modules, "scrabble_native", FakeNative)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    assert ensure_rust_klv2("nwl23")

    calls = 0
    original_stat = Path.stat

    def counting_stat(path, *args, **kwargs):
        nonlocal calls
        if path == table.resolve():
            calls += 1
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", counting_stat)
    assert ensure_rust_klv2("nwl23")
    assert calls == 1
    assert FakeNative.init_calls == 1


def test_native_bridge_klv2_sync_stats_configured_table_once(tmp_path, monkeypatch):
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    import scrabble_engine.klv2_reader as reader
    import scrabble_engine.native_bridge as native_bridge

    class FakeNative:
        init_calls = 0
        clear_calls = 0

        @classmethod
        def init_nwl23_klv2(cls, nodes, leaves):
            assert nodes and leaves == [42.25]
            cls.init_calls += 1

        @classmethod
        def nwl23_klv2_loaded(cls):
            return True

        @classmethod
        def clear_nwl23_klv2(cls):
            cls.clear_calls += 1

    table = tmp_path / "bridge-sync-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    assert reader._default_klv2() is not None
    monkeypatch.setitem(sys.modules, "scrabble_native", FakeNative)
    monkeypatch.setattr(reader, "_RUST_KLV2_SIGNATURE", None)
    target = table.resolve()
    calls = 0
    original_stat = Path.stat

    def counting_stat(path, *args, **kwargs):
        nonlocal calls
        if path == target:
            calls += 1
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", counting_stat)
    native_bridge._sync_macondo_klv2(SimpleNamespace(name="nwl23"))

    assert calls == 1
    assert FakeNative.init_calls == 1
    assert FakeNative.clear_calls == 0


def test_concurrent_native_ensures_install_table_once(tmp_path, monkeypatch):
    import sys
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    import scrabble_engine.klv2_reader as reader

    class FakeNative:
        loaded = False
        init_calls = 0
        init_lock = threading.Lock()

        @classmethod
        def init_nwl23_klv2(cls, nodes, leaves):
            assert nodes and leaves == [42.25]
            with cls.init_lock:
                cls.init_calls += 1
            time.sleep(0.03)
            cls.loaded = True

        @classmethod
        def nwl23_klv2_loaded(cls):
            return cls.loaded

    table = tmp_path / "concurrent-local-table.klv2"
    _write_one_word_klv2(table)
    monkeypatch.setitem(sys.modules, "scrabble_native", FakeNative)
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    monkeypatch.setattr(reader, "_RUST_KLV2_SIGNATURE", None)
    start = threading.Barrier(8)

    def ensure_after_barrier():
        start.wait()
        return ensure_rust_klv2("nwl23")

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(lambda _index: ensure_after_barrier(), range(8)))

    assert results == [True] * 8
    assert FakeNative.init_calls == 1
