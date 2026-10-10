import random
from itertools import permutations

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile


def lexicon(*words: str) -> Lexicon:
    return Lexicon(list(words))


def tiles(letters: str) -> list[Tile]:
    return [Tile("?", True) if character == "?" else Tile(character) for character in letters]


def key_of(placements) -> tuple:
    return tuple(sorted((item.row, item.col, item.letter, item.is_blank) for item in placements))


def generated_map(board: Board, rack: str, words: Lexicon) -> dict[tuple, int]:
    found = {}
    for move in generate_plays(board, tiles(rack), words):
        found[move.placement_key()] = move.score
    return found


def brute_map(board: Board, rack: str, words: Lexicon) -> dict[tuple, int]:
    letters = list(rack)
    sequences: list[tuple[str, ...]] = []
    for length in range(1, len(letters) + 1):
        seen = set()
        for perm in permutations(range(len(letters)), length):
            sequence = tuple(letters[index] for index in perm)
            if sequence not in seen:
                seen.add(sequence)
                sequences.append(sequence)
    found: dict[tuple, int] = {}
    for horizontal in (True, False):
        direction = "H" if horizontal else "V"
        for fixed in range(15):
            for start in range(15):
                if start > 0 and _at(board, fixed, start - 1, horizontal) is not None:
                    continue
                for end in range(start + 1, 15):
                    if end < 14 and _at(board, fixed, end + 1, horizontal) is not None:
                        continue
                    holes = [index for index in range(start, end + 1) if _at(board, fixed, index, horizontal) is None]
                    if not holes:
                        continue
                    for sequence in sequences:
                        if len(sequence) != len(holes):
                            continue
                        placements = []
                        for letter, index in zip(sequence, holes):
                            row, col = (fixed, index) if horizontal else (index, fixed)
                            placements.append(Placement(row, col, letter, False))
                        try:
                            scored = score_placements(board, placements, words, direction=direction)
                        except IllegalMove:
                            continue
                        found[key_of(placements)] = scored.score
    return found


def _at(board: Board, fixed: int, index: int, horizontal: bool):
    if index < 0 or index > 14:
        return None
    row, col = (fixed, index) if horizontal else (index, fixed)
    return board.grid[row][col]


def assert_same(board: Board, rack: str, words: Lexicon) -> None:
    generated = generated_map(board, rack, words)
    brute = brute_map(board, rack, words)
    assert generated == brute, {
        "missing": sorted(set(brute) - set(generated))[:8],
        "extra": sorted(set(generated) - set(brute))[:8],
        "score_mismatch": [
            (key, generated[key], brute[key])
            for key in generated.keys() & brute.keys()
            if generated[key] != brute[key]
        ][:8],
    }


def test_opening_at_and_ta_has_eight_moves():
    words = lexicon("AT", "TA")
    moves = generate_plays(Board(), tiles("AT"), words)
    assert len(moves) == 8
    assert {move.score for move in moves} == {4}
    assert {move.main_word for move in moves} == {"AT", "TA"}
    assert_same(Board(), "AT", words)


def test_extension_hook_and_bridge():
    words = lexicon("CAT", "CATS", "AT", "ACT")
    board = Board()
    board.place(7, 6, Tile("C"))
    board.place(7, 7, Tile("A"))
    board.place(7, 8, Tile("T"))
    moves = generate_plays(board, tiles("S"), words)
    assert len(moves) == 1
    assert moves[0].main_word == "CATS"
    assert moves[0].score == 6
    assert_same(board, "S", words)

    bridge = Board()
    bridge.place(7, 6, Tile("A"))
    bridge.place(7, 8, Tile("T"))
    bridged = generate_plays(bridge, tiles("C"), words)
    assert [(move.main_word, move.score) for move in bridged] == [("ACT", 10)]
    assert_same(bridge, "C", words)


def test_parallel_play_matches_brute():
    words = lexicon("AT", "ON", "NO", "AO", "TN", "TO", "AN")
    board = Board()
    board.place(7, 7, Tile("A"))
    board.place(7, 8, Tile("T"))
    moves = generated_map(board, "ON", words)
    target = key_of([Placement(8, 7, "O", False), Placement(8, 8, "N", False)])
    assert moves[target] == 8
    assert_same(board, "ON", words)


def test_blank_opening_scores_two():
    words = lexicon("AT", "TA")
    moves = generate_plays(Board(), tiles("?T"), words)
    assert moves
    assert all(any(item.is_blank for item in move.placements) for move in moves)
    assert {move.score for move in moves} == {2}


def test_random_racks_match_brute():
    words = lexicon("AA", "AT", "TA", "HAT", "CAT", "ACT", "TH", "HA", "AH", "AHA", "THAT")
    rng = random.Random(4)
    alphabet = "ACHT"
    for _ in range(6):
        rack = "".join(rng.choice(alphabet) for _ in range(3))
        assert_same(Board(), rack, words)
