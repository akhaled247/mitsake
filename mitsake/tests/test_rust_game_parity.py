"""R1-3: Rust game_apply matches Python Game.apply on shared scenarios."""

from __future__ import annotations

import copy

import pytest

from tests.physical_fixtures import ending_position, reduce_bag

from scrabble_engine.game import ENDGAME_TRANSFER, Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, placements_from_word
from scrabble_engine.rules import Placement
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
        game = ending_position(WORDS, mode)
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
    reduce_bag(game, 7)
    exchanged = next(t.token() for t in game.racks[0] if t.token() != game.bag[-1].token())
    _apply_both(game, Move(kind="exchange", exchange=(exchanged,)))

    short = Game.new(WORDS, seed=3)
    reduce_bag(short, 6)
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


def test_blank_play_and_exchange_parity():
    game = None
    for seed in range(1, 500):
        candidate = Game.new(WORDS, seed=seed)
        tokens = [tile.token() for tile in candidate.racks[0]]
        if "?" in tokens and "T" in tokens:
            game = candidate
            break
    assert game is not None
    direction, placements = placements_from_word(game.board, "8H", "AT")
    blank_placements = tuple(
        Placement(p.row, p.col, p.letter, p.letter == "A") for p in placements
    )
    _apply_both(game, Move(kind="play", placements=blank_placements, direction=direction))
    assert any(
        cell is not None and cell.is_blank and cell.letter == "A"
        for row in game.board.grid
        for cell in row
    )

    exchange_game = None
    for seed in range(1, 500):
        candidate = Game.new(WORDS, seed=seed)
        if "?" in [tile.token() for tile in candidate.racks[0]]:
            exchange_game = candidate
            break
    assert exchange_game is not None
    _apply_both(exchange_game, Move(kind="exchange", exchange=("?",)))


def test_five_turn_replay_script():
    game = Game.new(WORDS, seed=9)
    moves = [Move(kind="pass"), Move(kind="pass")]
    for move in moves:
        _apply_both(game, move)
    assert game.consecutive_zeros == 2
    assert game.turn == 0


def _assert_native_rejects_without_mutating(snapshot: dict, move: Move, match: str | None = None):
    before = copy.deepcopy(snapshot)
    with pytest.raises(IllegalMove, match=match):
        native_game_apply(snapshot, move, lexicon=WORDS)
    assert snapshot == before


def test_native_rejected_exchange_leaves_snapshot_reusable():
    game = Game.new(WORDS, seed=5)
    snap = _game_snapshot(game)
    present = snap["rack0"][0]
    absent = next(token for token in [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "?"] if token not in snap["rack0"])
    _assert_native_rejects_without_mutating(
        snap, Move(kind="exchange", exchange=(present, absent)), "rack does not have"
    )
    move = Move(kind="exchange", exchange=(present,))
    rust = native_game_apply(snap, move, lexicon=WORDS)
    game.apply(move)
    _assert_snapshots_equal(game, rust)


def test_native_rejected_empty_exchange_and_short_bag_are_atomic():
    game = Game.new(WORDS, seed=5)
    snap = _game_snapshot(game)
    _assert_native_rejects_without_mutating(
        snap, Move(kind="exchange", exchange=()), "at least one"
    )

    short = Game.new(WORDS, seed=5)
    reduce_bag(short, 6)
    short_snap = _game_snapshot(short)
    _assert_native_rejects_without_mutating(
        short_snap,
        Move(kind="exchange", exchange=(short_snap["rack0"][0],)),
        "7",
    )


def test_native_rejected_play_on_occupied_square_is_atomic():
    game = Game.new(WORDS, seed=7)
    direction, placements = placements_from_word(game.board, "8H", "AT")
    game.apply(Move(kind="play", placements=tuple(placements), direction=direction))
    snap = _game_snapshot(game)
    move = Move(
        kind="play",
        placements=(Placement(7, 7, "A", False),),
        direction="H",
    )
    _assert_native_rejects_without_mutating(snap, move)


def test_native_rejects_over_and_unknown_move_atomically():
    game = Game.new(WORDS, seed=1)
    snap = _game_snapshot(game)
    over_snap = {**snap, "over": True}
    _assert_native_rejects_without_mutating(over_snap, Move(kind="pass"), "game is over")
    _assert_native_rejects_without_mutating(snap, Move(kind="teleport"), "unknown move kind")


def test_native_rejects_malformed_snapshot_inputs_atomically():
    game = Game.new(WORDS, seed=1)
    base = _game_snapshot(game)

    bad_mode = {**base, "endgame_mode": "bogus"}
    _assert_native_rejects_without_mutating(bad_mode, Move(kind="pass"), "endgame mode")

    bad_turn = {**base, "turn": 2}
    _assert_native_rejects_without_mutating(bad_turn, Move(kind="pass"), "turn")

    bad_board = {**base, "board": bytes(10)}
    _assert_native_rejects_without_mutating(bad_board, Move(kind="pass"), "225")

    bad_zeros = {**base, "consecutive_zeros": 7}
    _assert_native_rejects_without_mutating(bad_zeros, Move(kind="pass"), "consecutive_zeros")

    bad_distribution = copy.deepcopy(base)
    for index, token in enumerate(bad_distribution["rack0"]):
        if token != "?":
            bad_distribution["rack0"][index] = "Z" if token != "Z" else "A"
            break
    else:
        raise AssertionError("expected a nonblank rack tile")
    _assert_native_rejects_without_mutating(bad_distribution, Move(kind="pass"), "tile invariant")
