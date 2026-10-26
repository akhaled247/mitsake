import random

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.move_gen_context import BoardGenContext
from scrabble_engine.tiles import Tile


def reference_mask(lexicon: Lexicon, prefix: str, suffix: str) -> int:
    if not prefix and not suffix:
        return (1 << 26) - 1
    mask = 0
    for index, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        if len(prefix) + 1 + len(suffix) < 2:
            continue
        if prefix + letter + suffix in lexicon.words:
            mask |= 1 << index
    return mask


def test_cross_mask_matches_set_lookup():
    words = Lexicon(["AT", "ON", "NO", "AO", "TN", "TO", "AN", "CAT", "ACT", "HAT"])
    board = Board()
    board.place(7, 7, Tile("A"))
    board.place(7, 8, Tile("T"))
    ctx = BoardGenContext(board.fingerprint(), (words.name, words.path), frozenset())
    assert ctx.cross_mask(board, words, 8, 7, True) == words.cross_letter_mask("A", "")
    assert words.cross_letter_mask("A", "T") == reference_mask(words, "A", "T")


def test_cross_mask_random_prefixes():
    words = Lexicon(["AA", "AB", "BA", "BB", "ABC", "ABCD", "CAT", "AT", "TA"])
    rng = random.Random(1)
    alphabet = "ABCD"
    for _ in range(30):
        prefix = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 3)))
        suffix = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 3)))
        assert words.cross_letter_mask(prefix, suffix) == reference_mask(words, prefix, suffix)
