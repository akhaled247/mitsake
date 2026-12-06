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
            game.board.place(row, col, tile)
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
