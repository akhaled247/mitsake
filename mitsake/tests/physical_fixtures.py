"""Place surplus inventory away from the active lane of small rules fixtures."""

from scrabble_engine.game import Game
from scrabble_engine.tiles import Tile, make_bag


def reduce_bag(game, to_size):
    positions = ((r, c) for r in range(15) if r not in (6, 7, 8) for c in range(15))
    while len(game.bag) > to_size:
        tile = game.bag.pop()
        game.board.place(*next(positions), Tile("E", True) if tile.is_blank else tile)
    game.assert_tile_invariant()


def ending_position(lexicon, mode):
    # Extend the old zero-point C to CAT. The newly covered center doubles
    # A + T to four, preserving both original two-tile settlement witnesses.
    game = Game(lexicon, seed=0, endgame_mode=mode)
    pool = make_bag()
    for tile in (Tile("A"), Tile("T"), Tile("?", True)):
        pool.remove(tile)
    game.board.place(7, 6, Tile("C", True))
    game.racks = [[Tile("A"), Tile("T")], [pool.pop() for _ in range(7)]]
    game.bag = pool
    reduce_bag(game, 0)
    return game
