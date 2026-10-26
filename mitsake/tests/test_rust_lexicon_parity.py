"""R1-4: Rust trie membership matches Python Lexicon."""

from __future__ import annotations

import pytest

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.native_bridge import _ensure_trie

pytest.importorskip("scrabble_native")


def test_membership_sample_words():
    lex = Lexicon(["CAT", "DOG"])
    _ensure_trie(lex)
    import scrabble_native

    for word, expect in [("CAT", True), ("DOG", True), ("ZZZ", False), ("", False), ("cat", True)]:
        assert scrabble_native.trie_contains(word) is expect


def test_reload_when_lexicon_identity_changes():
    import scrabble_native

    first = Lexicon(["AA", "AB"])
    second = Lexicon(["XY", "ZZ"])
    _ensure_trie(first)
    assert scrabble_native.trie_contains("AA")
    assert not scrabble_native.trie_contains("XY")
    _ensure_trie(second)
    assert scrabble_native.trie_contains("XY")
    assert not scrabble_native.trie_contains("AA")
