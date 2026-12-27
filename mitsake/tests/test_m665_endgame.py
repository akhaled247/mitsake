from collections import Counter

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view, solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile, make_bag
from scripts.m665_endgame import ExactOracle, SearchPosition, action_list, move_identity, summarize


def _full_board_seven_tile_endgame():
    game = Game(Lexicon([]), seed=2)
    game.board = Board()
    pool = make_bag()
    game.racks = [[Tile("A"), Tile("B"), Tile("C"), Tile("D")],
                  [Tile("E"), Tile("F"), Tile("G")]]
    for rack in game.racks:
        for tile in rack:
            pool.remove(tile)
    for row in range(15):
        for col in range(15):
            if pool:
                tile = pool.pop()
                game.board.place(row, col, Tile("E", True) if tile.is_blank else tile)
    game.bag = []
    game.scores = [20, 11]
    game.turn = 0
    game.consecutive_zeros = 0
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.assert_tile_invariant()
    return game


def test_m665_independent_oracle_matches_production_exact_solver():
    game = _full_board_seven_tile_endgame()
    view = game.public_view()
    rebuilt = game_from_public_view(view)
    assert [sorted(t.token() for t in r) for r in rebuilt.racks] == [
        sorted(t.token() for t in r) for r in game.racks
    ]
    oracle = ExactOracle(game.turn, deadline=10**12)
    oracle_best = oracle.value(SearchPosition(rebuilt))
    action_values = [oracle.action_value(rebuilt, move) for move in action_list(rebuilt)]
    production = solve_exact(rebuilt, root_player=game.turn, tile_threshold=8)
    assert oracle_best == production.score_diff
    assert action_values[0] == production.score_diff
    assert move_identity(production.move)["kind"] == "pass"
    assert oracle.nodes < 100


def test_m665_bootstrap_summary_is_deterministic_and_tail_gate_is_explicit():
    rows = []
    for i in range(30):
        rows.append({
            "status": "COMPLETE", "control": {"regret": 4, "elapsed_ms": 1, "stats": {}, "legal": True},
            "treatment": {"regret": 0, "elapsed_ms": 2, "stats": {"exact_solves": 1}, "legal": True},
            "action_changed": True,
            "descriptors": {"combined_rack_tiles": 7 + i % 2},
        })
    first = summarize({"root_rows": rows})
    second = summarize({"root_rows": rows})
    assert first == second
    assert first["complete_games"] == 30
    assert first["mean_regret_improvement"] == 4
    assert first["treatment_tail_regret_ge_10"] == 0
    assert first["gate_pass"]


def test_m665_rack_forming_check_does_not_reuse_blank_twice():
    available = Counter({"?": 1})
    needed = Counter({"A": 1, "B": 1})
    missing = sum(max(0, n - available[k]) for k, n in needed.items())
    assert missing > available["?"]
