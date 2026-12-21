from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_move import macondo_paren_word_to_dots, parse_macondo_play_line
from scrabble_engine.moves import notation
from scrabble_engine.tiles import Tile


def test_multi_tile_parenthesized_run_matches_emitted_dots_and_preserves_board_blank():
    board = Board()
    board.place(12, 12, Tile("W"))
    board.place(13, 12, Tile("O", is_blank=True))
    lexicon = Lexicon(["WOK"])

    rank1 = parse_macondo_play_line(board, "M13 (WO)K", lexicon)
    emitted = parse_macondo_play_line(board, "M13 ..K", lexicon)

    assert macondo_paren_word_to_dots("(WO)K") == "..K"
    assert rank1.main_word == emitted.main_word == "WOK"
    assert rank1.placement_key() == emitted.placement_key() == ((14, 12, "K", False),)
    assert rank1.score == emitted.score
    assert board.grid[13][12] == Tile("O", is_blank=True)
    canonical = notation(board, rank1)
    assert parse_macondo_play_line(board, canonical, lexicon).placement_key() == rank1.placement_key()


def test_m1072_single_through_tile_rank1_matches_emitted_play():
    board = Board()
    board.place(5, 7, Tile("R"))
    lexicon = Lexicon(["JARL"])

    rank1 = parse_macondo_play_line(board, "6F JA(R)L", lexicon)
    emitted = parse_macondo_play_line(board, "6F JA.L", lexicon)

    assert macondo_paren_word_to_dots("JA(R)L") == "JA.L"
    assert rank1.main_word == emitted.main_word == "JARL"
    assert rank1.placement_key() == emitted.placement_key()
    assert rank1.score == emitted.score
    assert parse_macondo_play_line(board, notation(board, rank1), lexicon).placement_key() == rank1.placement_key()


def test_blank_assignment_identity_survives_parse():
    board = Board()
    lexicon = Lexicon(["AT"])

    blank = parse_macondo_play_line(board, "H8 aT", lexicon)
    face_value = parse_macondo_play_line(board, "H8 AT", lexicon)

    assert blank.placement_key() == ((7, 7, "A", True), (8, 7, "T", False))
    assert face_value.placement_key() == ((7, 7, "A", False), (8, 7, "T", False))
    assert blank.placement_key() != face_value.placement_key()


def test_siu_dot_coordinate_separator_matches_shell_notation():
    board = Board()
    lexicon = Lexicon(["RUMINA"])

    siu = parse_macondo_play_line(board, "8H.RUMINA", lexicon)
    shell = parse_macondo_play_line(board, "8H RUMINA", lexicon)

    assert siu.placement_key() == shell.placement_key()
    assert siu.score == shell.score


def test_siu_exchange_notation_matches_macondo_shell_exchange():
    board = Board()
    lexicon = Lexicon(["AT"])

    siu = parse_macondo_play_line(board, "ex.AB?", lexicon)
    shell = parse_macondo_play_line(board, "EXCH AB?", lexicon)

    assert siu.kind == shell.kind == "exchange"
    assert siu.exchange == shell.exchange == ("A", "B", "?")


def test_parenthesized_through_run_rejects_malformed_groups():
    import pytest

    from scrabble_engine.rules import IllegalMove

    for text in ("(WO", "WO)", "()", "(W(O))"):
        with pytest.raises(IllegalMove):
            macondo_paren_word_to_dots(text)
