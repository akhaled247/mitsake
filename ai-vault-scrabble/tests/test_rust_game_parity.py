"""R1-3: Rust game_apply matches Python Game.apply on shared scenarios."""

from __future__ import annotations

import pytest

from scrabble_engine.game import ENDGAME_TRANSFER, Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, placements_from_word
from scrabble_engine.native_bridge import native_game_apply, pack_board_cells
from scrabble_engine.rules import IllegalMove

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA", "CAT", "HAT", "ACT", "AA", "HI"])


def _game_snapshot(game: Game) -> dict:
    return {
        "endgame_mode": game.endgame_mode,
        "turn": game.turn,
        "scores": tuple(game.scores),
        "consecutive_zeros": game.consecutive_zeros,
        "over": game.over,
        "end_reason": game.end_reason,
        "rack0": [t.token() for t in game.racks[0]],
        "rack1": [t.token() for t in game.racks[1]],
        "bag": [t.token() for t in game.bag],
        "board": pack_board_cells(game.board),
        "rng_state": game.to_dict()["rng_state"],
    }


def _assert_snapshots_equal(py_game: Game, rust_out: dict) -> None:
    assert rust_out["turn"] == py_game.turn
    assert list(rust_out["scores"]) == list(py_game.scores)
    assert rust_out["consecutive_zeros"] == py_game.consecutive_zeros
    assert rust_out["over"] == py_game.over
    assert rust_out["end_reason"] == py_game.end_reason
    assert rust_out["rack0"] == [t.token() for t in py_game.racks[0]]
    assert rust_out["rack1"] == [t.token() for t in py_game.racks[1]]
    assert rust_out["bag"] == [t.token() for t in py_game.bag]
    assert bytes(rust_out["board"]) == pack_board_cells(py_game.board)


def _apply_both(game: Game, move: Move) -> None:
    snap = _game_snapshot(game)
    rust = native_game_apply(snap, move, lexicon=WORDS)
    game.apply(move)
    _assert_snapshots_equal(game, rust)


def test_six_passes_match_python():
    game = Game.new(WORDS, seed=1)
    py_values = [sum(t.value for t in rack) for rack in game.racks]
    for _ in range(6):
        _apply_both(game, Move(kind="pass"))
    assert game.over and game.end_reason == "six_zeros"
    assert game.scores == [-py_values[0], -py_values[1]]


def test_playout_wespa_double_and_transfer():
    for mode, expect_transfer in (("wespa_double", False), (ENDGAME_TRANSFER, True)):
        game = _ending_position(mode)
        opponent_value = sum(t.value for t in game.racks[1])
        direction, placements = placements_from_word(game.board, "8H", "AT")
        move = Move(kind="play", placements=tuple(placements), direction=direction)
        _apply_both(game, move)
        assert game.over and game.end_reason == "playout"
        if expect_transfer:
            assert game.scores[0] == 4 + opponent_value
            assert game.scores[1] == -opponent_value
        else:
            assert game.scores[0] == 4 + 2 * opponent_value
            assert game.scores[1] == 0


def test_exchange_and_illegal_exchange():
    game = Game.new(WORDS, seed=3)
    while len(game.bag) > 7:
        game.racks[1].append(game.bag.pop())
    exchanged = next(t.token() for t in game.racks[0] if t.token() != game.bag[-1].token())
    _apply_both(game, Move(kind="exchange", exchange=(exchanged,)))

    short = Game.new(WORDS, seed=3)
    while len(short.bag) > 6:
        short.racks[1].append(short.bag.pop())
    letter = short.racks[0][0].token()
    snap = _game_snapshot(short)
    with pytest.raises(IllegalMove, match="7"):
        native_game_apply(snap, Move(kind="exchange", exchange=(letter,)), lexicon=WORDS)
    with pytest.raises(IllegalMove, match="7"):
        short.apply(Move(kind="exchange", exchange=(letter,)))


def test_rejected_play_unchanged():
    game = Game.new(WORDS, seed=4)
    snap = _game_snapshot(game)
    direction, placements = placements_from_word(game.board, "8H", "QQ")
    with pytest.raises(IllegalMove):
        native_game_apply(
            snap,
            Move(kind="play", placements=tuple(placements), direction=direction),
            lexicon=WORDS,
        )
    with pytest.raises(IllegalMove):
        game.apply(Move(kind="play", placements=tuple(placements), direction=direction))


def test_five_turn_replay_script():
    game = Game.new(WORDS, seed=9)
    moves = [Move(kind="pass"), Move(kind="pass")]
    for move in moves:
        _apply_both(game, move)
    assert game.consecutive_zeros == 2
    assert game.turn == 0


def _ending_position(mode: str) -> Game:
    from scrabble_engine.tiles import Tile

    game = Game.new(WORDS, seed=0, endgame_mode=mode)
    pool = game.racks[0] + game.racks[1] + game.bag

    def take(letter: str) -> Tile:
        for index, tile in enumerate(pool):
            if not tile.is_blank and tile.letter == letter:
                return pool.pop(index)
        raise AssertionError(letter)

    game.racks[0] = [take("A"), take("T")]
    game.racks[1] = pool
    game.bag = []
    game.turn = 0
    game.board = game.board.__class__()
    game.assert_tile_invariant()
    return game
