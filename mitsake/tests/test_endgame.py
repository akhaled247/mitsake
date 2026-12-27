from scrabble_engine.board import Board
from scrabble_engine.endgame import bag_empty_exact_eligible, solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile, make_bag


WORDS = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT"])


def _consume_tiles(pool: list, needed: list) -> None:
    for tile in needed:
        for index, candidate in enumerate(pool):
            if candidate.is_blank == tile.is_blank and candidate.letter == tile.letter:
                pool.pop(index)
                break
        else:
            raise AssertionError(f"missing tile {tile.token()}")


def _game_with_tiles(
    lexicon: Lexicon,
    on_board: list,
    racks: list[list],
    *,
    empty_bag: bool = True,
) -> Game:
    pool = make_bag()
    game = Game(lexicon, seed=0)
    game.board = Board()
    for row, col, letter in on_board:
        tile = Tile(letter)
        game.board.place(row, col, tile)
        _consume_tiles(pool, [tile])
    game.racks = racks
    for rack in racks:
        _consume_tiles(pool, rack)
    if empty_bag:
        row = col = 0
        while pool:
            while row < 15 and game.board.grid[row][col] is not None:
                col += 1
                if col >= 15:
                    col = 0
                    row += 1
            if row >= 15:
                raise AssertionError("not enough board space for leftover tiles")
            tile = pool.pop()
            game.board.place(row, col, Tile("E", True) if tile.is_blank else tile)
        game.bag = []
    else:
        game.bag = pool
    game.scores = [10, 5]
    game.turn = 0
    game.consecutive_zeros = 0
    game.over = False
    game.assert_tile_invariant()
    return game


def _hook_cats_position() -> Game:
    return _game_with_tiles(
        WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S")], [Tile("E"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
    )


def test_exact_solver_picks_winning_hook():
    game = _hook_cats_position()
    assert bag_empty_exact_eligible(game)
    result = solve_exact(game)
    assert result.move is not None
    assert result.move.main_word == "CATS"
    assert result.move.score == 6
    assert result.score_diff > 0


def test_exact_solver_when_only_pass_plays():
    game = _game_with_tiles(
        WORDS,
        [(7, 7, "A"), (7, 8, "T")],
        [[Tile("Z")], [Tile("Q"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
    )
    result = solve_exact(game)
    assert result.move is not None


def test_expanded_threshold_solves_eight_rack_tiles():
    from scrabble_engine.agents import SearchAgent

    game = _game_with_tiles(
        Lexicon([]),
        [],
        [[Tile("E")] * 4, [Tile("R")] * 4],
    )
    assert not bag_empty_exact_eligible(game)
    assert bag_empty_exact_eligible(game, 10)
    result = solve_exact(game, tile_threshold=10)
    assert result.nodes > 0

    agent = SearchAgent(exact_endgame_tile_threshold=10)
    assert agent.choose(game.public_view()) is not None
    assert agent.last_stats is not None
    assert agent.last_stats.exact_seconds > 0


def test_bounded_outcome_solver_matches_exact_category_and_keeps_legal_fallback():
    from scrabble_engine.native_bridge import (
        native_prove_endgame_outcome_bounded,
        native_solve_endgame_outcome_dfpn_bounded,
        native_solve_endgame_outcome_bounded,
        native_solve_exact,
    )

    def pass_only_game(lead):
        game = Game(Lexicon([]), seed=1)
        game.board = Board()
        pool = make_bag()
        racks = [[Tile("E")] * 4, [Tile("R")] * 4]
        for rack in racks:
            _consume_tiles(pool, rack)
        game.racks = racks
        cell = 0
        for tile in pool:
            placed = Tile("Z", is_blank=True) if tile.is_blank else tile
            game.board.place(cell // 15, cell % 15, placed)
            cell += 1
        game.bag = []
        game.scores = [20 + lead, 20]
        game.turn = 0
        game.consecutive_zeros = 5
        game.over = False
        game.assert_tile_invariant()
        return game

    # Empty lexicon gives valid, pass-only 8-tile states, covering W/D/L and pass.
    for lead, expected in ((1, 1), (0, 0), (-1, -1)):
        state = pass_only_game(lead)
        oracle = native_solve_exact(state, root_player=state.turn, max_rack_tiles=10)
        category, move, complete, _, _ = native_solve_endgame_outcome_bounded(
            state, time_budget_ms=2000, root_player=state.turn, max_rack_tiles=10
        )
        assert complete
        assert category == expected == (1 if oracle.score_diff > 0 else 0 if oracle.score_diff == 0 else -1)
        assert move.kind == "pass"
        dfpn = native_solve_endgame_outcome_dfpn_bounded(
            state, time_budget_ms=2000, root_player=state.turn,
            max_rack_tiles=10, node_limit=100_000,
        )
        assert dfpn["complete"]
        assert dfpn["category"] == expected
        assert dfpn["move"].kind == "pass"
        state.apply(move)

        fixed = pass_only_game(lead)
        fixed.turn = 1
        fixed.consecutive_zeros = 4
        oracle_fixed = native_solve_exact(fixed, root_player=0, max_rack_tiles=10)
        fixed_category, _, fixed_complete, _ = native_prove_endgame_outcome_bounded(
            fixed, root_player=0, time_budget_ms=2000, max_rack_tiles=10
        )
        assert fixed_complete
        assert fixed_category == (1 if oracle_fixed.score_diff > 0 else 0 if oracle_fixed.score_diff == 0 else -1)

    timed = pass_only_game(0)
    category, move, complete, _, _ = native_solve_endgame_outcome_bounded(
        timed, time_budget_ms=0, root_player=timed.turn, max_rack_tiles=10
    )
    assert not complete and category is None and move.kind == "pass"
    dfpn_timed = native_solve_endgame_outcome_dfpn_bounded(
        timed, time_budget_ms=0, root_player=timed.turn,
        max_rack_tiles=10, node_limit=100_000,
    )
    assert not dfpn_timed["complete"]
    assert dfpn_timed["category"] is None
    assert dfpn_timed["move"].kind == "pass"
    unknown, _, completed, _ = native_prove_endgame_outcome_bounded(
        timed, root_player=0, time_budget_ms=0, max_rack_tiles=10
    )
    assert not completed and unknown is None
    timed.apply(move)


def test_cutoff_bounds_are_not_reused_as_exact_scores(monkeypatch):
    """A transposition first visited with a narrow window must be re-searched."""
    import copy
    import scrabble_engine.endgame as endgame

    # True root values: A=5, B=8, C=7. Searching A first cuts off S
    # after its 6-point child, though its exact value is 10. Reusing 6
    # for B incorrectly selects C and reports 7 instead of B's 8.
    edges = {
        "root": ["A", "B", "C"],
        "A": ["five", "S"],
        "B": ["S", "eight"],
        "S": ["six", "ten"],
    }
    values = {"five": 5, "eight": 8, "six": 6, "ten": 10, "C": 7}

    class Position:
        def __init__(self, name="root"):
            self.name = name

        @property
        def turn(self):
            return 1 if self.name in ("A", "B") else 0

        @property
        def over(self):
            return self.name in values

        def apply(self, move):
            self.name = move

    monkeypatch.setattr(endgame, "bag_empty_exact_eligible", lambda *args: True)
    monkeypatch.setattr(endgame, "_state_key", lambda state, root: (state.name, root))
    monkeypatch.setattr(endgame, "_clone_for_search", copy.copy)
    monkeypatch.setattr(endgame, "_legal_actions", lambda state: edges[state.name])
    monkeypatch.setattr(endgame, "_utility", lambda state, root: values[state.name])
    memo = {}
    result = endgame.solve_exact(Position(), memo=memo)
    assert (result.move, result.score_diff) == ("B", 8)
    # Reusing the same caller-owned exact-value memo preserves the answer.
    repeated = endgame.solve_exact(Position(), memo=memo)
    assert (repeated.move, repeated.score_diff) == ("B", 8)
