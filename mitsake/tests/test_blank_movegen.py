"""Independent blank-aware move-generation oracles.

The production trie is not the reference. Expected moves come from hand
arithmetic and from an exhaustive window enumerator that only calls
`score_placements` (the rules checker). A shared generator bug cannot hide
inside that enumerator.
"""

from __future__ import annotations

import random
from itertools import permutations

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_max_score
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile, make_bag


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


def _alphabet(words: Lexicon) -> str:
    return "".join(sorted({character for word in words.words for character in word}))


def _sequences(rack: str, alphabet: str) -> list[tuple[tuple[str, bool], ...]]:
    """Rack assignments. '?' expands to every lexicon letter, marked blank."""
    items = tuple(rack)
    found: list[tuple[tuple[str, bool], ...]] = []
    seen: set[tuple[tuple[str, bool], ...]] = set()

    def fill(chosen: tuple[int, ...], index: int, acc: list[tuple[str, bool]]) -> None:
        if index == len(chosen):
            sequence = tuple(acc)
            if sequence not in seen:
                seen.add(sequence)
                found.append(sequence)
            return
        tile = items[chosen[index]]
        if tile == "?":
            for letter in alphabet:
                acc.append((letter, True))
                fill(chosen, index + 1, acc)
                acc.pop()
        else:
            acc.append((tile, False))
            fill(chosen, index + 1, acc)
            acc.pop()

    for length in range(1, len(items) + 1):
        for chosen in permutations(range(len(items)), length):
            fill(chosen, 0, [])
    return found


def _at(board: Board, fixed: int, index: int, horizontal: bool):
    if index < 0 or index > 14:
        return None
    row, col = (fixed, index) if horizontal else (index, fixed)
    return board.grid[row][col]


def oracle_map(board: Board, rack: str, words: Lexicon) -> dict[tuple, int]:
    """Every placement window, scored only by the rules checker."""
    sequences = _sequences(rack, _alphabet(words))
    found: dict[tuple, int] = {}
    for horizontal in (True, False):
        direction = "H" if horizontal else "V"
        for fixed in range(15):
            for start in range(15):
                if start > 0 and _at(board, fixed, start - 1, horizontal) is not None:
                    continue
                for end in range(start, 15):
                    if end < 14 and _at(board, fixed, end + 1, horizontal) is not None:
                        continue
                    holes = [
                        index
                        for index in range(start, end + 1)
                        if _at(board, fixed, index, horizontal) is None
                    ]
                    if not holes:
                        continue
                    for sequence in sequences:
                        if len(sequence) != len(holes):
                            continue
                        placements = []
                        for (letter, is_blank), index in zip(sequence, holes):
                            row, col = (fixed, index) if horizontal else (index, fixed)
                            placements.append(Placement(row, col, letter, is_blank))
                        try:
                            scored = score_placements(board, placements, words, direction=direction)
                        except IllegalMove:
                            continue
                        found[key_of(placements)] = scored.score
    return found


def assert_oracle(board: Board, rack: str, words: Lexicon) -> dict[tuple, int]:
    generated = generated_map(board, rack, words)
    brute = oracle_map(board, rack, words)
    assert generated == brute, {
        "missing": sorted(set(brute) - set(generated))[:8],
        "extra": sorted(set(generated) - set(brute))[:8],
        "score_mismatch": [
            (key, generated[key], brute[key])
            for key in generated.keys() & brute.keys()
            if generated[key] != brute[key]
        ][:8],
    }
    summary = generate_plays_max_score(board, tiles(rack), words)
    assert summary.count == len(generated)
    assert summary.max_score == (max(generated.values()) if generated else 0)
    for move in generate_plays(board, tiles(rack), words):
        scored = score_placements(board, move.placements, words, direction=move.direction)
        assert scored.score == move.score
        assert scored.main_word == move.main_word
        for placement in move.placements:
            assert board.grid[placement.row][placement.col] is None
    return generated


def test_blank_represents_several_letters_on_the_opening():
    words = lexicon("AT", "TO")
    generated = assert_oracle(Board(), "?T", words)
    # Center is a double word. Blank face value is 0, so both words score 2.
    at = key_of([Placement(7, 7, "A", True), Placement(7, 8, "T", False)])
    to = key_of([Placement(7, 7, "T", False), Placement(7, 8, "O", True)])
    assert generated[at] == 2
    assert generated[to] == 2
    assert sum(1 for key in generated if any(item[3] for item in key)) == len(generated)
    horizontal = [key for key in generated if len({item[0] for item in key}) == 1]
    vertical = [key for key in generated if len({item[1] for item in key}) == 1]
    assert horizontal and vertical


def test_two_blanks_score_zero_through_center():
    words = lexicon("AT", "TA")
    generated = assert_oracle(Board(), "??", words)
    both = key_of([Placement(7, 7, "A", True), Placement(7, 8, "T", True)])
    # (0 + 0) * double-word = 0. No letter points, multiplier still applies.
    assert generated[both] == 0
    assert set(generated.values()) == {0}


def test_duplicate_letters_and_one_blank():
    words = lexicon("AA")
    generated = assert_oracle(Board(), "A?A", words)
    both_real = key_of([Placement(7, 6, "A", False), Placement(7, 7, "A", False)])
    blank_on_center = key_of([Placement(7, 6, "A", False), Placement(7, 7, "A", True)])
    blank_beside = key_of([Placement(7, 6, "A", True), Placement(7, 7, "A", False)])
    # Center double word. Real A is 1; blank is 0.
    assert generated[both_real] == 4
    assert generated[blank_on_center] == 2
    assert generated[blank_beside] == 2
    assert len(generated) == 12


def test_one_tile_blank_hook_horizontal_and_vertical():
    board = Board()
    board.place(7, 6, Tile("A"))
    words = lexicon("AT", "TA")
    generated = assert_oracle(board, "?", words)
    # T blank on the center double word: (existing A 1 + blank 0) * 2 = 2.
    assert generated[key_of([Placement(7, 7, "T", True)])] == 2
    # (7, 5) is ordinary: existing A 1 + blank 0 = 1.
    assert generated[key_of([Placement(7, 5, "T", True)])] == 1
    # (6, 6) is a double letter. Blank stays 0, so the word is still 1.
    assert generated[key_of([Placement(6, 6, "T", True)])] == 1
    assert generated[key_of([Placement(8, 6, "T", True)])] == 1
    assert len(generated) == 4


def test_blank_in_main_word_and_cross_word():
    board = Board()
    board.place(6, 7, Tile("C"))
    words = lexicon("AT", "TA", "CA", "CAT")
    generated = assert_oracle(board, "?T", words)
    # Main AT: blank A on center double word + T 1 → 2.
    # Cross CA: existing C 3 + blank 0, times the same double word → 6. Total 8.
    cross = key_of([Placement(7, 7, "A", True), Placement(7, 8, "T", False)])
    assert generated[cross] == 8
    # CAT along row 6: C existing 3, blank A on a double letter (still 0), T 1 → 4.
    cat = key_of([Placement(6, 8, "A", True), Placement(6, 9, "T", False)])
    assert generated[cat] == 4


def test_cross_check_rejects_blank_letter():
    board = Board()
    board.place(6, 7, Tile("Z"))
    words = lexicon("AT", "TA")
    generated = assert_oracle(board, "?T", words)
    assert generated == {}
    rejected = key_of([Placement(7, 7, "A", True), Placement(7, 8, "T", False)])
    assert rejected not in generated


def test_blank_on_corner_triple_word():
    board = Board()
    board.place(0, 1, Tile("A"))
    words = lexicon("AT", "TA")
    generated = assert_oracle(board, "?", words)
    # Blank on (0, 0) triple word: (0 + existing A 1) * 3 = 3.
    assert generated[key_of([Placement(0, 0, "T", True)])] == 3
    # (0, 2) ordinary: 1. (1, 1) double word under a blank: (1 + 0) * 2 = 2.
    assert generated[key_of([Placement(0, 2, "T", True)])] == 1
    assert generated[key_of([Placement(1, 1, "T", True)])] == 2
    assert len(generated) == 3


def test_blank_already_on_board_is_not_a_rack_blank():
    board = Board()
    board.place(7, 7, Tile("A", is_blank=True))
    words = lexicon("AT", "TA")
    generated = assert_oracle(board, "T", words)
    # Premium on the center was used when the blank was placed. T is 1.
    assert generated[key_of([Placement(7, 8, "T", False)])] == 1
    assert generated[key_of([Placement(7, 6, "T", False)])] == 1
    assert all(not item[3] for key in generated for item in key)


def test_bingo_blank_on_center_is_hand_scored():
    words = lexicon("ABCDEFG")
    moves = generate_plays(Board(), tiles("ABCDEF?"), words)
    wanted = key_of(
        [
            Placement(7, 1, "A", False),
            Placement(7, 2, "B", False),
            Placement(7, 3, "C", False),
            Placement(7, 4, "D", False),
            Placement(7, 5, "E", False),
            Placement(7, 6, "F", False),
            Placement(7, 7, "G", True),
        ]
    )
    found = {move.placement_key(): move.score for move in moves}
    # Col 3 is double letter (C = 3*2). Center double word. Blank G is 0.
    # (1 + 3 + 6 + 2 + 1 + 4 + 0) * 2 + 50 bingo = 84.
    assert found[wanted] == 84
    summary = generate_plays_max_score(Board(), tiles("ABCDEF?"), words)
    assert summary.count == len(moves)
    assert summary.max_score == max(move.score for move in moves)


def test_random_blank_racks_match_oracle():
    words = lexicon("AA", "AT", "TA", "TO", "CAT", "ACT")
    rng = random.Random(11)
    alphabet = "ACTO?"
    for _ in range(6):
        rack = "".join(rng.choice(alphabet) for _ in range(3))
        assert_oracle(Board(), rack, words)


def _sealed(words: Lexicon, rack: str, board_tiles: list[tuple[int, int, str, bool]]) -> Game:
    pool = make_bag()

    def take(letter: str, blank: bool) -> Tile:
        for index, tile in enumerate(pool):
            if blank and tile.is_blank:
                pool.pop(index)
                return Tile(letter, True) if letter != "?" else Tile("?", True)
            if not blank and not tile.is_blank and tile.letter == letter:
                return pool.pop(index)
        raise AssertionError(f"missing {letter} blank={blank}")

    board = Board()
    for row, col, letter, blank in board_tiles:
        board.place(row, col, take(letter, blank))
    game = Game(words, seed=0)
    game.board = board
    game.racks[0] = [take("?", True) if character == "?" else take(character, False) for character in rack]
    game.racks[1] = [pool.pop() for _ in range(7)]
    game.bag = pool
    game.assert_tile_invariant()
    return game


def test_generated_blank_play_conserves_tiles_and_roundtrips():
    words = lexicon("AT", "TA", "CAT", "CA")
    game = _sealed(words, "?T", [(6, 7, "C", False)])
    moves = generate_plays(game.board, game.racks[0], words)
    chosen = next(
        move
        for move in moves
        if move.placement_key()
        == key_of([Placement(7, 7, "A", True), Placement(7, 8, "T", False)])
    )
    assert chosen.score == 8
    game.apply(chosen)
    assert game.scores[0] == 8
    assert game.board.grid[7][7].token() == "a"
    assert game.board.grid[7][7].is_blank is True
    assert game.board.grid[7][8].token() == "T"
    game.assert_tile_invariant()
    restored = Game.from_dict(game.to_dict(), words)
    assert restored.board.grid[7][7].letter == "A"
    assert restored.board.grid[7][7].is_blank is True
    assert restored.scores == game.scores
    assert restored.blank_total() == 2


def test_rejected_blank_play_leaves_state_unchanged():
    words = lexicon("AT", "TA")
    game = _sealed(words, "?", [])
    before = game.to_dict()
    with pytest.raises(IllegalMove):
        game.apply(
            Move(
                kind="play",
                placements=(Placement(7, 7, "Z", True), Placement(7, 8, "Z", False)),
                direction="H",
            )
        )
    assert game.to_dict() == before


def test_native_trie_follows_each_lexicon_object():
    """In-memory lists share a name and path. The native trie must still change."""
    pytest.importorskip("scrabble_native")
    board = Board()
    rack = tiles("??")
    at = lexicon("AT", "TA")
    to = lexicon("TO")
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
    try:
        expect_at = generate_plays_max_score(board, rack, at)
        expect_to = generate_plays_max_score(board, rack, to)
        monkeypatch.setenv("SCRABBLE_NATIVE", "1")
        got_at = generate_plays_max_score(board, rack, at)
        got_to = generate_plays_max_score(board, rack, to)
    finally:
        monkeypatch.undo()
    assert (got_at.count, got_at.max_score) == (expect_at.count, expect_at.max_score)
    assert (got_to.count, got_to.max_score) == (expect_to.count, expect_to.max_score)
    assert got_at.count != got_to.count


def test_cross_masks_follow_each_memory_lexicon():
    """Same board fingerprint and name ``memory`` must not share cross masks."""
    from scrabble_engine.move_gen_context import clear_board_gen_context_cache, get_board_gen_context

    clear_board_gen_context_cache()
    board = Board()
    board.place(7, 7, Tile("A"))
    at = lexicon("AT", "TA")
    aa = lexicon("AA")
    first = get_board_gen_context(board, at)
    at_mask = first.cross_mask(board, at, 6, 7, True)
    second = get_board_gen_context(board, aa)
    aa_mask = second.cross_mask(board, aa, 6, 7, True)
    assert first is not second
    assert (at_mask & 1) == 0
    assert (aa_mask & 1) == 1


def test_native_blank_fixtures_match_python_summary():
    pytest.importorskip("scrabble_native")
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setenv("SCRABBLE_NATIVE", "1")
    try:
        words = lexicon("AT", "TA", "TO", "CA", "CAT", "AA")
        fixtures = [
            (Board(), "??"),
            (Board(), "?T"),
            (Board(), "A?A"),
        ]
        hooked = Board()
        hooked.place(6, 7, Tile("C"))
        fixtures.append((hooked, "?T"))
        corner = Board()
        corner.place(0, 1, Tile("A"))
        fixtures.append((corner, "?"))
        for board, rack in fixtures:
            plays = generate_plays(board, tiles(rack), words)
            summary = generate_plays_max_score(board, tiles(rack), words)
            assert summary.count == len(plays)
            assert summary.max_score == (max(move.score for move in plays) if plays else 0)
    finally:
        monkeypatch.undo()
