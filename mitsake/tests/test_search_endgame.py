from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import EXACT_ENDGAME_TILE_THRESHOLD, game_from_public_view, public_view_exact_eligible, solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from test_endgame import _hook_cats_position


WORDS = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT"])


def test_game_from_public_view_matches_known_racks():
    game = _hook_cats_position()
    view = game.public_view(0)
    rebuilt = game_from_public_view(view)
    assert len(rebuilt.bag) == 0
    assert [t.token() for t in rebuilt.racks[0]] == [t.token() for t in game.racks[0]]
    assert sorted(t.token() for t in rebuilt.racks[1]) == sorted(t.token() for t in game.racks[1])
    exact = solve_exact(rebuilt)
    assert exact.move is not None
    assert exact.move.main_word == "CATS"


def test_search_agent_uses_exact_endgame_on_empty_bag():
    game = _hook_cats_position()
    view = game.public_view(0)
    move = SearchAgent(seed=1, candidates=2, trials=2, exact_endgame=True).choose(view)
    assert move.main_word == "CATS"
    assert move.score == 6


def test_exact_endgame_threshold_blocks_large_racks():
    game = Game.new(WORDS, seed=1)
    position = 0
    while game.bag:
        row, col = divmod(position, 15)
        position += 1
        if game.board.grid[row][col] is None:
            tile = game.bag.pop()
            game.board.grid[row][col] = Tile("E", True) if tile.is_blank else tile
    game.board.sync_placed_count()
    game.assert_tile_invariant()
    assert len(game.racks[0]) + len(game.racks[1]) > EXACT_ENDGAME_TILE_THRESHOLD
    view = game.public_view()
    assert not public_view_exact_eligible(view)


def test_search_agent_sampling_when_exact_disabled(monkeypatch):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    move = SearchAgent(seed=1, candidates=2, trials=2, exact_endgame=False).choose(view)
    assert move.kind in ("play", "exchange", "pass")
