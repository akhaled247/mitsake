"""Full-minimax oracle for solve_exact.

The oracle evaluates every legal action. It never prunes and it never reads
the production transposition table. Its own cache stores a value only after
every action has been evaluated, and the cache key includes the root player.
"""

from scrabble_engine.board import Board
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.tiles import Tile, make_bag


def test_anytime_exact_incumbent_remains_opt_in():
    assert SearchAgent().exact_endgame_keep_completed_action is False
    assert SearchAgent(exact_endgame_keep_completed_action=True).exact_endgame_keep_completed_action is True
    assert SearchAgent().exact_endgame_root_order == 0
    assert SearchAgent(exact_endgame_root_order=13).exact_endgame_root_order == 13


def test_bounded_exact_search_receives_opt_in_root_pvs(monkeypatch):
    from scrabble_engine import agents as agents_module
    from scrabble_engine.endgame import EndgameResult
    from scrabble_engine import native_bridge

    game = finished_game(
        Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"]),
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S")], [Tile("E"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
        (10, 5),
        0,
    )
    seen = {}

    def bounded(_game, **kwargs):
        seen.update(kwargs)
        return EndgameResult(score_diff=5, move=pass_move(), nodes=1, exact=False), False, 1.0

    monkeypatch.setattr(native_bridge, "native_solve_exact_bounded", bounded)
    monkeypatch.setattr(agents_module, "rust_engine_enabled", lambda: True)
    agent = SearchAgent(
        rollout_depth=2,
        total_decision_deadline_ms=1200.0,
        exact_endgame_keep_completed_action=True,
        exact_endgame_root_order=13,
    )
    agent.choose(game.public_view())
    assert seen["root_order"] == 13
    assert seen["preserve_completed_root_action"] is True


def _consume(pool: list, needed: list) -> None:
    for tile in needed:
        for index, candidate in enumerate(pool):
            if candidate.is_blank == tile.is_blank and candidate.letter == tile.letter:
                pool.pop(index)
                break
        else:
            raise AssertionError(f"missing {tile.token()}")


def finished_game(
    lexicon: Lexicon,
    on_board: list[tuple[int, int, str]],
    racks: list[list[Tile]],
    scores: tuple[int, int],
    zeros: int,
) -> Game:
    pool = make_bag()
    game = Game(lexicon, seed=0)
    game.board = Board()
    for row, col, letter in on_board:
        tile = Tile(letter)
        game.board.place(row, col, tile)
        _consume(pool, [tile])
    game.racks = [list(racks[0]), list(racks[1])]
    for rack in game.racks:
        _consume(pool, rack)
    row = col = 0
    while pool:
        while row < 15 and game.board.grid[row][col] is not None:
            col += 1
            if col >= 15:
                col = 0
                row += 1
        tile = pool.pop()
        if tile.is_blank and tile.letter == "?":
            # Rack blanks on the board need a designated letter for movegen and Rust packing.
            tile = Tile("E", True)
        game.board.place(row, col, tile)
    game.bag = []
    game.scores = [scores[0], scores[1]]
    game.turn = 0
    game.consecutive_zeros = zeros
    game.over = False
    game.assert_tile_invariant()
    return game


def _actions(game: Game):
    return generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon) + [pass_move()]


def _clone(game: Game) -> Game:
    data = game.to_dict()
    data["history"] = []
    data["over"] = False
    data["end_reason"] = None
    data["adjustment"] = None
    return Game.from_dict(data, game.lexicon)


def _utility(game: Game, root_player: int) -> int:
    return game.scores[root_player] - game.scores[1 - root_player]


def oracle_value(game: Game, root_player: int, memo: dict) -> int:
    key = (
        root_player,
        tuple(tuple(cell.token() if cell is not None else None for cell in row) for row in game.board.grid),
        tuple(sorted(tile.token() for tile in game.racks[0])),
        tuple(sorted(tile.token() for tile in game.racks[1])),
        game.turn,
        tuple(game.scores),
        game.consecutive_zeros,
        game.over,
        game.end_reason,
        id(game.lexicon),
    )
    cached = memo.get(key)
    if cached is not None:
        return cached
    if game.over:
        value = _utility(game, root_player)
        memo[key] = value
        return value
    if game.turn == root_player:
        best = -10**9
        for move in _actions(game):
            child = _clone(game)
            child.apply(move)
            best = max(best, oracle_value(child, root_player, memo))
    else:
        best = 10**9
        for move in _actions(game):
            child = _clone(game)
            child.apply(move)
            best = min(best, oracle_value(child, root_player, memo))
    memo[key] = best
    return best


def oracle_choice(game: Game, root_player: int | None = None) -> tuple[int, str]:
    if root_player is None:
        root_player = game.turn
    maximizing = game.turn == root_player
    best_value = -10**9 if maximizing else 10**9
    best_label = ""
    memo: dict = {}
    for move in _actions(game):
        child = _clone(game)
        child.apply(move)
        value = oracle_value(child, root_player, memo)
        if (maximizing and value > best_value) or (not maximizing and value < best_value):
            best_value = value
            best_label = move.kind if move.kind != "play" else move.main_word
    return best_value, best_label


def _label(move) -> str:
    if move is None or move.kind != "play":
        return move.kind if move is not None else ""
    return move.main_word


HOOK_WORDS = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT"])
WIDE_WORDS = Lexicon(
    [
        "AA", "AB", "AD", "AE", "AH", "AI", "AL", "AM", "AN", "AR", "AS", "AT", "AW", "AX", "AY",
        "BA", "BE", "BI", "BO", "BY", "DO", "GO", "NO", "SO", "TO",
        "CAT", "ACT", "DOG", "GOD", "SAT", "CAB", "DAB", "BAD",
    ]
)


def test_hook_and_pass_match_full_minimax():
    hook = finished_game(
        HOOK_WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S")], [Tile("E"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
        (10, 5),
        0,
    )
    result = solve_exact(hook)
    value, word = oracle_choice(hook)
    assert result.score_diff == value
    assert _label(result.move) == word == "CATS"

    passing = finished_game(
        Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"]),
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
        (10, 5),
        5,
    )
    result = solve_exact(passing)
    value, word = oracle_choice(passing)
    assert result.score_diff == value == -5
    assert result.move.kind == "pass"
    assert word == "pass"


def test_loose_cutoff_line_does_not_change_the_root():
    """AB horizontal is worth 5. A cutoff can back up 19 for that line.

    BI is searched first and is worth more than 19, so the root stays on BI.
    This locks that observation. It does not prove every cutoff is safe.
    """
    game = finished_game(
        WIDE_WORDS,
        [(7, 7, "A")],
        [[Tile("I"), Tile("B")], [Tile("O"), Tile("C")]],
        (20, 5),
        0,
    )
    ab = next(
        move
        for move in _actions(game)
        if move.main_word == "AB" and move.direction == "H" and move.row == 7 and move.col == 7
    )
    child = _clone(game)
    child.apply(ab)
    assert oracle_value(child, 0, {}) == 5
    result = solve_exact(game)
    value, word = oracle_choice(game)
    assert word == "BI"
    assert result.score_diff == value
    assert _label(result.move) == "BI"


def test_shared_memo_keeps_each_root_perspective():
    words = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"])
    game = finished_game(
        words,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
        (10, 5),
        5,
    )
    memo: dict = {}
    first = solve_exact(game, root_player=0, memo=memo)
    second = solve_exact(game, root_player=1, memo=memo)
    fresh = solve_exact(game, root_player=1)
    assert first.move.kind == "pass" and first.score_diff == -5
    assert second.score_diff == fresh.score_diff
    assert _label(second.move) == _label(fresh.move)


def test_shared_memo_does_not_reuse_another_lexicon():
    board = [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")]
    racks = [[Tile("S"), Tile("Z")], [Tile("A"), Tile("E")]]
    narrow = finished_game(Lexicon(["CATS"]), board, racks, (10, 0), 0)
    wide = finished_game(Lexicon(["CATS", "AE", "EA"]), board, racks, (10, 0), 0)
    memo: dict = {}
    solve_exact(narrow, memo=memo)
    shared = solve_exact(wide, memo=memo)
    fresh = solve_exact(wide)
    assert shared.score_diff == fresh.score_diff
    assert _label(shared.move) == _label(fresh.move)
