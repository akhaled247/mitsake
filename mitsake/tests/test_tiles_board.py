from scrabble_engine.board import PREMIUMS, Board
from scrabble_engine.tiles import DISTRIBUTION, LETTER_VALUES, make_bag


def test_distribution_and_values():
    assert sum(DISTRIBUTION.values()) == 100
    assert LETTER_VALUES["J"] == 8
    assert LETTER_VALUES["Q"] == 10
    assert LETTER_VALUES["A"] == 1
    bag = make_bag()
    assert len(bag) == 100
    assert sum(tile.is_blank for tile in bag) == 2
    assert sum(tile.value for tile in bag if tile.is_blank) == 0


def test_premium_counts_and_symmetry():
    counts = {"": 0, "DL": 0, "TL": 0, "DW": 0, "TW": 0}
    for row in range(15):
        assert len(PREMIUMS[row]) == 15
        for col in range(15):
            counts[PREMIUMS[row][col]] += 1
            assert PREMIUMS[row][col] == PREMIUMS[14 - row][14 - col]
    assert counts == {"": 164, "DL": 24, "TL": 12, "DW": 17, "TW": 8}
    assert PREMIUMS[7][7] == "DW"
    assert PREMIUMS[0][0] == "TW"
    assert PREMIUMS[0][3] == "DL"
    assert PREMIUMS[1][5] == "TL"


def test_board_render_marks_center():
    rendered = Board().render()
    assert "*" in rendered
    assert "A B C D E F G H I J K L M N O" in rendered
