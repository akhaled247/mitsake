"""Adversarial checks on the public Python / native interfaces."""
from copy import deepcopy

import pytest

from scrabble_engine.endgame import solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move
from scrabble_engine.native_bridge import (
    native_game_apply,
    native_list_plays,
    native_score_placements,
    native_solve_exact,
    native_solve_exact_bounded,
)
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile
from tests.test_endgame_oracle import finished_game
from tests.test_rust_game_parity import _game_snapshot

WORDS = Lexicon(["AT", "TA", "CAT"])


def test_public_load_cannot_opt_out_of_inventory_checks():
    data = Game.new(WORDS, seed=7).to_dict()
    data["_synthetic_tile_state"] = True
    data["bag"] = [token if token == "?" else "Z" for token in data["bag"]]
    with pytest.raises(RuntimeError, match="tile invariant"):
        Game.from_dict(data, WORDS)


@pytest.mark.parametrize("change", [
    {"board": []}, {"board": [[None] * 14 for _ in range(15)]},
    {"turn": 2}, {"turn": -1}, {"turn": True},
    {"consecutive_zeros": 6}, {"consecutive_zeros": -1},
    {"over": 0}, {"end_reason": "six_zeros"}, {"scores": [10]},
    {"scores": [0, 1_100_000_000]}, {"scores": [0, 0.25]}, {"version": 42},
])
def test_load_rejects_malformed_state_even_with_correct_totals(change):
    data = Game.new(WORDS, seed=7).to_dict()
    with pytest.raises(ValueError):
        Game.from_dict({**data, **change}, WORDS)


def test_save_load_does_not_alias_history_or_adjustment():
    game = Game.new(WORDS, seed=7)
    game.apply(pass_move())
    data = game.to_dict()
    saved = deepcopy(data)
    other = Game.from_dict(data, WORDS)
    other.history[0]["scores"][0] += 1
    other.apply(pass_move())
    assert data == saved == game.to_dict()
    for _ in range(5):
        game.apply(pass_move())
    terminal = game.to_dict()
    terminal["adjustment"]["deducted"][0] += 1
    assert terminal["adjustment"] != game.adjustment


def test_mutation_before_failed_final_check_never_escapes(monkeypatch):
    game = Game.new(WORDS, seed=7)
    original = deepcopy(game.to_dict())
    board, rack, bag, scores, history, rng = (
        game.board, game.racks[0], game.bag, game.scores, game.history, game.rng
    )
    fp = board.fingerprint()

    def reject_after_commit_work(pending):
        assert len(pending.history) == 1
        raise RuntimeError("injected postcondition failure")

    monkeypatch.setattr(Game, "assert_tile_invariant", reject_after_commit_work)
    for action in (
        pass_move(),
        Move("exchange", exchange=(rack[0].token(),)),
        Move("play", (Placement(7, 7, "A"), Placement(7, 8, "T")), direction="H"),
    ):
        with pytest.raises(RuntimeError, match="injected postcondition"):
            game.apply(action)
        assert game.to_dict() == original
        assert game.board is board and board.fingerprint() == fp
        assert game.racks[0] is rack and game.bag is bag
        assert game.scores is scores and game.history is history and game.rng is rng


def test_unknown_rules_mode_rejects_all_actions_without_mutating():
    game = Game.new(WORDS, seed=7)
    game.endgame_mode = "unknown"
    snap = _game_snapshot(game)
    before = deepcopy(game.to_dict())
    for action in (pass_move(), Move("exchange", exchange=("A",)),
                   Move("play", (Placement(7, 7, "A"), Placement(7, 8, "T")))):
        with pytest.raises(IllegalMove, match="endgame mode"):
            game.apply(action)
        with pytest.raises(IllegalMove, match="endgame mode"):
            native_game_apply(snap, action, lexicon=WORDS)
        assert game.to_dict() == before


@pytest.mark.parametrize("points", [
    [(0, 0, "A"), (0, 1, "T")],  # center missed
    [(7, 7, "A"), (7, 8, "T"), (7, 8, "T")],  # duplicate
    [(7, 7, "A"), (7, 8, "T"), (10, 8, "E")],  # off-axis
    [(7, 7, "A"), (7, 15, "T")], [(15, 7, "A")], [(-1, 7, "T")],
    [(7, 7, "AT")], [(7, 7, "")], [(7, 7, "a")], [(7, 7, "A", 1)],
])
def test_invalid_placement_rejected_before_scoring_and_state_changes(points):
    game = Game.new(WORDS, seed=7)
    snap = _game_snapshot(game)
    original = deepcopy(snap)
    action = Move("play", tuple(Placement(*point) for point in points), direction="H")
    for scorer in (score_placements, native_score_placements):
        with pytest.raises(IllegalMove):
            scorer(game.board, action.placements, WORDS, direction="H")
    with pytest.raises(IllegalMove):
        native_game_apply(snap, action, lexicon=WORDS)
    with pytest.raises(IllegalMove):
        game.apply(action)
    assert snap == original == _game_snapshot(game)


def test_connection_flag_and_implicit_axis():
    game = Game.new(WORDS, seed=7)
    off = [Placement(0, 0, "A"), Placement(0, 1, "T")]
    for scorer in (score_placements, native_score_placements):
        assert scorer(game.board, off, WORDS, direction="H", enforce_connection=False).score == 6
    action = Move("play", (Placement(7, 7, "A"), Placement(8, 7, "T")))
    snap = native_game_apply(_game_snapshot(game), action, lexicon=WORDS)
    game.apply(action)
    assert bytes(snap["board"]) == _game_snapshot(game)["board"]
    assert list(snap["scores"]) == game.scores == [4, 0]
    hook = [Placement(6, 7, "C")]
    for scorer in (score_placements, native_score_placements):
        assert scorer(game.board, hook, WORDS, direction="").main_word == "CAT"
        with pytest.raises(IllegalMove):
            scorer(game.board, off, WORDS, direction="H")
        with pytest.raises(IllegalMove):
            scorer(game.board, hook, WORDS, direction="BAD")


def test_corrupt_blank_encoding_and_rack_cardinality():
    game = Game.new(WORDS, seed=7)
    data = game.to_dict()
    with pytest.raises(ValueError):
        Game.from_dict({**data, "racks": data["racks"] + [["Z"]]}, WORDS)
    data["racks"][0].append(data["bag"].pop())
    with pytest.raises(ValueError):
        Game.from_dict(data, WORDS)
    snap = _game_snapshot(game)
    snap["bag"].remove("?")
    for bad in (0x80, 0x9B, 0xFF):
        corrupt = {**snap, "board": bytes([bad]) + bytes(224)}
        with pytest.raises(IllegalMove, match="board cell"):
            native_game_apply(corrupt, pass_move(), lexicon=WORDS)
    snap["bag"].append("a")
    with pytest.raises(IllegalMove, match="blank"):
        native_game_apply(snap, pass_move(), lexicon=WORDS)
    data = game.to_dict()
    data["bag"][data["bag"].index("?")] = "a"
    with pytest.raises(RuntimeError, match="blank"):
        Game.from_dict(data, WORDS)


def test_lexical_revision_invalidates_caches_and_traversal():
    lex = Lexicon(["BBB"])
    board = Game.new(lex, seed=7).board
    rack = (Tile("A"), Tile("T"))
    before = lex.cache_token()
    for generate in (generate_plays, native_list_plays):
        assert not generate(board, rack, lex)
    lex.add("at")
    assert lex.cache_token() != before
    for generate in (generate_plays, native_list_plays):
        assert {m.main_word for m in generate(board, rack, lex)} == {"AT"}
    stable = lex.cache_token()
    lex.add("AT")
    lex.add("éT")
    assert stable == lex.cache_token()
    assert lex.words == {"BBB", "AT"}


def test_exact_rejects_invalid_perspective_then_reuses_native_trie():
    game = finished_game(Lexicon([]), [], [[Tile("A")], [Tile("B")]], (1, 0), 5)
    for solve in (solve_exact, native_solve_exact):
        with pytest.raises(ValueError, match="root player"):
            solve(game, root_player=2)
        assert solve(game).score_diff == 3
    with pytest.raises(ValueError, match="root player"):
        native_solve_exact_bounded(game, root_player=2, time_budget_ms=0)
    assert native_solve_exact(game).score_diff == 3
    game.scores = [0, 1_100_000_000]
    for solve in (solve_exact, native_solve_exact):
        with pytest.raises(ValueError, match="score"):
            solve(game)


def test_unconnected_scoring_probe_preserves_arithmetic_but_is_not_playable():
    points = [Placement(0, i, "A") for i in range(8)]
    lex = Lexicon(["AAAAAAAA"])
    board = Game.new(lex, seed=3).board
    for scorer in (score_placements, native_score_placements):
        assert scorer(board, points, lex, direction="H", enforce_connection=False).score == 81
        with pytest.raises(IllegalMove):
            scorer(board, points, lex, direction="H")
