import pytest

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile


def lex(*words: str) -> Lexicon:
    return Lexicon(list(words))


def place(pairs) -> list[Placement]:
    return [Placement(row, col, letter, blank) for row, col, letter, blank in pairs]


def test_opening_at_through_center_scores_4():
    scored = score_placements(
        Board(),
        place([(7, 7, "A", False), (7, 8, "T", False)]),
        lex("AT", "TA"),
        direction="H",
    )
    assert scored.score == 4
    assert scored.main_word == "AT"
    assert scored.words == ("AT",)


def test_hello_shape_double_word_and_double_letter():
    # H on the row-8 double letter (col D / index 3), O on the center double word.
    # (4*2 + 1 + 1 + 1 + 1) * 2 = 24. Five tiles, no bingo.
    scored = score_placements(
        Board(),
        place(
            [
                (7, 3, "H", False),
                (7, 4, "E", False),
                (7, 5, "L", False),
                (7, 6, "L", False),
                (7, 7, "O", False),
            ]
        ),
        lex("HELLO"),
        direction="H",
    )
    assert scored.score == 24


def test_blank_scores_zero_but_word_premium_still_applies():
    scored = score_placements(
        Board(),
        place([(7, 7, "A", True), (7, 8, "T", False)]),
        lex("AT"),
        direction="H",
    )
    assert scored.score == 2


def test_blank_on_double_letter_stays_zero():
    scored = score_placements(
        Board(),
        place(
            [
                (7, 3, "H", True),
                (7, 4, "E", False),
                (7, 5, "L", False),
                (7, 6, "L", False),
                (7, 7, "O", False),
            ]
        ),
        lex("HELLO"),
        direction="H",
    )
    assert scored.score == 8


def test_existing_letter_does_not_reuse_premium():
    board = Board()
    board.place(7, 3, Tile("A", False))
    scored = score_placements(board, place([(7, 4, "T", False)]), lex("AT"), direction="H")
    assert scored.score == 2
    assert scored.main_word == "AT"


def test_bingo_added_after_multiplier():
    scored = score_placements(
        Board(),
        place([(7, col, letter, False) for col, letter in enumerate("RETAINS", start=4)]),
        lex("RETAINS"),
        direction="H",
    )
    assert scored.score == 64
    assert scored.words == ("RETAINS",)


def test_two_double_words_and_bingo():
    scored = score_placements(
        Board(),
        place([(4, col, letter, False) for col, letter in enumerate("RETAINS", start=4)]),
        lex("RETAINS"),
        direction="H",
        enforce_connection=False,
    )
    assert scored.score == 78


def test_two_triple_words_with_double_letter():
    scored = score_placements(
        Board(),
        place([(0, col, "A", False) for col in range(8)]),
        lex("AAAAAAAA"),
        direction="H",
        enforce_connection=False,
    )
    assert scored.score == 81


def test_cross_word_shares_the_new_premium():
    board = Board()
    board.place(7, 7, Tile("A", False))
    board.place(7, 8, Tile("T", False))
    scored = score_placements(
        board,
        place([(8, 7, "O", False), (8, 8, "N", False)]),
        lex("AT", "ON", "AO", "TN"),
        direction="H",
    )
    assert scored.main_word == "ON"
    assert set(scored.words) == {"ON", "AO", "TN"}
    assert scored.score == 8


def test_gap_opening_and_unknown_word():
    with pytest.raises(IllegalMove, match="gap"):
        score_placements(
            Board(),
            place([(7, 6, "A", False), (7, 8, "T", False)]),
            lex("AT"),
            direction="H",
        )
    with pytest.raises(IllegalMove, match="center"):
        score_placements(
            Board(),
            place([(0, 0, "A", False), (0, 1, "T", False)]),
            lex("AT"),
            direction="H",
        )
    with pytest.raises(IllegalMove, match="QI"):
        score_placements(
            Board(),
            place([(7, 7, "Q", False), (7, 8, "I", False)]),
            lex("AT"),
            direction="H",
        )


def test_diagonal_does_not_connect():
    board = Board()
    board.place(7, 7, Tile("A", False))
    with pytest.raises(IllegalMove, match="does not touch"):
        score_placements(
            board,
            place([(6, 5, "T", False), (6, 6, "O", False)]),
            lex("TO", "AT"),
            direction="H",
        )


def test_single_tile_vertical_hook_without_explicit_direction():
    # UI-style: one placement, no direction (was wrongly inferred as horizontal "P").
    board = Board()
    for col, letter in enumerate("CROAK", start=4):
        board.place(6, col, Tile(letter, False))
    board.place(7, 7, Tile("L", False))
    board.place(7, 8, Tile("A", False))
    board.place(7, 9, Tile("B", False))
    scored = score_placements(board, place([(5, 7, "P", False)]), lex("PAL", "CROAK", "LAB"))
    assert scored.main_word == "PAL"
    assert scored.direction == "V"
    assert scored.score == 5


def test_single_tile_vertical_hook_with_blank_direction():
    # The web payload omits direction, and the server used to pass "" through.
    # "" must not be scored as a one-letter horizontal word.
    board = Board()
    for col, letter in enumerate("CAT", start=7):
        board.place(7, col, Tile(letter, False))
    scored = score_placements(board, place([(6, 9, "O", False)]), lex("CAT", "OT"), direction="")
    assert scored.main_word == "OT"
    assert scored.direction == "V"
    assert "OT" in scored.words
