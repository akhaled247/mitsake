"""Check the full placement sets, every score, and action certificates."""

import itertools

import pytest

from scrabble_engine.board import Board
from scrabble_engine.endgame import solve_exact
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import all_actions, generate_plays
from scrabble_engine.native_bridge import (
    native_list_plays, native_prove_endgame_outcome_bounded,
    native_solve_endgame_outcome_bounded, native_solve_endgame_outcome_dfpn_bounded,
    native_solve_exact, native_solve_exact_bounded,
)
from scrabble_engine.tiles import Tile
from tests import reference_scrabble as oracle
from tests.test_endgame_oracle import finished_game


def _hand(tokens):
    return [Tile(x, x == "?") for x in tokens]


def _key(move):
    return tuple(sorted(((p.row, p.col), p.letter.lower() if p.is_blank else p.letter)
                        for p in move.placements))


def _check_plays(cells, rack, words):
    expected = oracle.plays(cells, rack, frozenset(words))
    board = Board()
    for (r, c), token in cells.items():
        board.place(r, c, Tile(token.upper(), token.islower()))
    tiles, lex = _hand(rack), Lexicon(words)
    for generator in (generate_plays, native_list_plays):
        moves = generator(board, tiles, lex)
        by_move = {_key(m): m.score for m in moves}
        assert len(by_move) == len(moves), generator.__name__
        assert by_move == expected, generator.__name__
    for bag_size in (6, 7):
        actions = all_actions(board, tiles, lex, bag_size)
        assert sum(m.kind == "pass" for m in actions) == 1
        trades = [m.exchange for m in actions if m.kind == "exchange"]
        assert len(trades) == len(set(trades))
        assert set(trades) == oracle.exchanges(rack, bag_size)
        assert len(actions) == len(expected) + len(trades) + 1
    return expected


def test_oracle_hand_checks():
    # 8 points from X and 1 from A, doubled in both crossing directions.
    assert oracle.plays({(6, 7): "A", (7, 6): "A"}, "X", {"AX"})[
        (((7, 7), "X"),)
    ] == 36
    assert oracle.plays({(6, 7): "a", (7, 6): "A"}, "?", {"AX"})[
        (((7, 7), "x"),)
    ] == 2
    assert oracle.plays({}, "RETAINS", {"RETAINS"})[
        tuple(((7, i), ch) for i, ch in enumerate("RETAINS", start=4))
    ] == 64
    assert oracle.endgame({}, "Q", "A", set(), 5) == {(): -9}


@pytest.mark.parametrize("cells,rack,words", [
    ({}, "RETAINS", ["RETAINS", "STAINER", "IN", "SAINT"]),
    ({}, "??A", ["AA", "AX", "XA", "AXA", "AAA"]),
    ({(0, 1): "A", (1, 0): "a"}, "T?AX", ["TA", "AT", "TAX", "AX", "AXA"]),
    ({(14, 14): "E", (14, 12): "T"}, "A?E", ["TEA", "ATE", "TEE", "TA", "AE"]),
    ({(7, 6): "A", (6, 7): "A"}, "X?A", ["AX", "AA", "XA", "AXA", "AXE"]),
    ({(7, 6): "a", (7, 8): "E", (6, 7): "I"}, "TN?", ["ATE", "ANE", "IN"]),
    ({(7, 7): "X"}, "AA", ["AA", "CAT"]),
])
def test_every_fit_and_score_including_transpose(cells, rack, words):
    original = _check_plays(cells, rack, words)
    reflected = _check_plays({(c, r): v for (r, c), v in cells.items()}, rack[::-1], words)
    assert reflected == {
        tuple(sorted(((c, r), x) for (r, c), x in play)): score
        for play, score in original.items()
    }


def test_exhaustive_racks_against_small_language():
    words = ["AA", "AB", "BA", "AAB", "ABA", "BAA"]
    for n in (1, 2, 3):
        for rack in itertools.combinations_with_replacement("AB?", n):
            if rack.count("?") <= 2:
                _check_plays({(3, 2): "A", (2, 3): "b", (3, 4): "A"}, "".join(rack), words)


def _sign(n):
    return int(n > 0) - int(n < 0)


@pytest.mark.parametrize("rack,other,zeros,words", [
    ("Q", "E", 5, ["ZZ"]),
    ("T", "Q", 2, ["AT", "TA"]),
    ("?", "T", 5, ["AT", "TA"]),
    ("TT", "S", 4, ["AT", "AS", "TA", "SAT"]),
    ("T", "SA", 0, ["AT", "AS", "TA", "SAT"]),
])
def test_spread_and_wdl_actions_with_shifts_and_timeout_recovery(rack, other, zeros, words):
    game = finished_game(Lexicon(words), [(7, 7, "A")], [_hand(rack), _hand(other)],
                         (0, 0), zeros)
    board = {(r, c): x.token() for r, row in enumerate(game.board.grid)
             for c, x in enumerate(row) if x is not None}
    gains = oracle.endgame(board, rack, other, frozenset(words), zeros)
    best = max(gains.values())
    memo = {}
    for delta in (-1, 0, 1):
        # Shift across loss, tie, and win without changing any best-spread action.
        game.scores = [200 + delta - best, 200]
        game.endgame_mode = "transfer" if delta == 0 else "wespa_double"
        before = game.to_dict()
        interrupted, complete, _ = native_solve_exact_bounded(game, time_budget_ms=0)
        assert not complete and not interrupted.exact and _key(interrupted.move) in gains
        aborted = native_solve_endgame_outcome_dfpn_bounded(game, time_budget_ms=0)
        assert not aborted["complete"] and aborted["category"] is None
        assert _key(aborted["move"]) in gains
        for player in (0, 1):
            perspective = delta if player == 0 else -delta
            bounded, complete, _ = native_solve_exact_bounded(
                game, root_player=player, time_budget_ms=2000)
            assert complete
            for result in (solve_exact(game, root_player=player, memo=memo),
                           native_solve_exact(game, root_player=player), bounded):
                assert result.exact and result.score_diff == perspective
                assert gains[_key(result.move)] == best
            category, _, complete, _ = native_prove_endgame_outcome_bounded(
                game, root_player=player, time_budget_ms=2000)
            assert complete and category == perspective
        dfpn = native_solve_endgame_outcome_dfpn_bounded(game, time_budget_ms=2000)
        outcome, action, complete, _, _ = native_solve_endgame_outcome_bounded(
            game, time_budget_ms=2000)
        assert complete and dfpn["complete"]
        assert outcome == delta == dfpn["category"]
        for certified in (action, dfpn["move"]):
            assert _sign(delta - best + gains[_key(certified)]) == delta
        assert game.to_dict() == before
