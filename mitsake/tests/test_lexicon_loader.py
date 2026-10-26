"""User-supplied lexicon loading. ENABLE stays a development list, not CSW24."""

import pytest

from scrabble_engine.board import Board
from scrabble_engine.lexicon import get_cached_lexicon, load_wordlist
from scrabble_engine.moves import generate_plays, generate_plays_max_score
from scrabble_engine.tiles import Tile


def test_missing_file_is_a_readable_error(tmp_path):
    missing = tmp_path / "nope.txt"
    with pytest.raises(ValueError, match="not found"):
        load_wordlist(missing)


def test_rejects_non_utf8(tmp_path):
    path = tmp_path / "bad.txt"
    path.write_bytes(b"\xff\xfeAT\n")
    with pytest.raises(ValueError, match="UTF-8"):
        load_wordlist(path)


def test_normalizes_case_newlines_and_duplicates(tmp_path):
    path = tmp_path / "words.txt"
    path.write_bytes(b"at\r\nAT\r\n  ta  \n\nA\nHELLO!\n")
    lexicon = load_wordlist(path)
    assert lexicon.words == {"AT", "TA"}
    assert lexicon.name == "words"
    assert lexicon.path == str(path)
    assert lexicon.contains("AT")
    node = lexicon.root.children["A"].children["T"]
    assert node.terminal is True


def test_empty_and_all_invalid_files_fail(tmp_path):
    empty = tmp_path / "empty.txt"
    empty.write_text("\n\n", encoding="utf-8")
    junk = tmp_path / "junk.txt"
    junk.write_text("A\n123\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no usable words"):
        load_wordlist(empty)
    with pytest.raises(ValueError, match="no usable words"):
        load_wordlist(junk)


def test_cache_reloads_when_file_changes(tmp_path):
    path = tmp_path / "live.txt"
    path.write_text("at\n", encoding="utf-8")
    first = get_cached_lexicon(str(path))
    assert len(first) == 1
    path.write_text("at\nta\ncat\n", encoding="utf-8")
    second = get_cached_lexicon(str(path))
    assert len(second) == 3
    assert second.words == {"AT", "TA", "CAT"}
    assert get_cached_lexicon(str(path)) is second


def test_custom_lexicon_python_native_summary_agrees(tmp_path):
    pytest.importorskip("scrabble_native")
    path = tmp_path / "tiny.txt"
    path.write_text("at\nta\n", encoding="utf-8")
    lexicon = load_wordlist(path)
    board = Board()
    rack = [Tile("A"), Tile("T")]
    plays = generate_plays(board, rack, lexicon)
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setenv("SCRABBLE_NATIVE", "1")
    try:
        summary = generate_plays_max_score(board, rack, lexicon)
    finally:
        monkeypatch.undo()
    assert summary.count == len(plays) == 8
    assert summary.max_score == 4
