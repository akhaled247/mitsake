import pytest

from scrabble_engine.game import ENDGAME_TRANSFER, Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, placements_from_word
from scrabble_engine.rules import IllegalMove
from scrabble_engine.tiles import Tile
from scrabble_engine.m692_public_data import deserialize_view, serialize_view


WORDS = Lexicon(["AT", "TA", "CAT", "HAT", "ACT", "AA", "HI"])


def test_deal_is_deterministic_and_conserves_tiles():
    first = Game.new(WORDS, seed=7)
    second = Game.new(WORDS, seed=7)
    assert [tile.token() for tile in first.racks[0]] == [tile.token() for tile in second.racks[0]]
    assert first.tile_total() == 100
    assert first.blank_total() == 2
    assert len(first.bag) == 86


def test_six_passes_deduct_racks():
    game = Game.new(WORDS, seed=1)
    values = [sum(tile.value for tile in rack) for rack in game.racks]
    for _ in range(6):
        game.apply(Move(kind="pass"))
    assert game.over
    assert game.end_reason == "six_zeros"
    assert game.scores == [-values[0], -values[1]]
    assert game.tile_total() == 100


def test_playout_uses_wespa_double_by_default_and_transfer_on_request():
    for mode, expect_transfer in (("wespa_double", False), (ENDGAME_TRANSFER, True)):
        game = _ending_position(mode)
        opponent_value = sum(tile.value for tile in game.racks[1])
        direction, placements = placements_from_word(game.board, "8H", "AT")
        game.apply(Move(kind="play", placements=tuple(placements), direction=direction))
        assert game.over
        assert game.end_reason == "playout"
        if expect_transfer:
            assert game.scores[0] == 4 + opponent_value
            assert game.scores[1] == -opponent_value
        else:
            assert game.scores[0] == 4 + 2 * opponent_value
            assert game.scores[1] == 0


def test_exchange_draws_before_returning_tiles():
    game = Game.new(WORDS, seed=3)
    while len(game.bag) > 7:
        game.racks[1].append(game.bag.pop())
    target = game.bag[-1].token()
    exchanged = next(tile.token() for tile in game.racks[0] if tile.token() != target)
    before = sum(tile.token() == target for tile in game.racks[0])
    game.apply(Move(kind="exchange", exchange=(exchanged,)))
    after = sum(tile.token() == target for tile in game.racks[0])
    assert after == before + 1
    assert any(tile.token() == exchanged for tile in game.bag)
    assert game.consecutive_zeros == 1
    assert game.turn == 1
    assert game.tile_total() == 100


def test_exchange_rejected_when_bag_is_short():
    game = Game.new(WORDS, seed=3)
    while len(game.bag) > 6:
        game.racks[1].append(game.bag.pop())
    letter = game.racks[0][0].token()
    with pytest.raises(IllegalMove, match="7"):
        game.apply(Move(kind="exchange", exchange=(letter,)))


def test_rejected_play_leaves_state_unchanged():
    game = Game.new(WORDS, seed=4)
    snapshot = (
        game.board.render(),
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        len(game.bag),
        list(game.scores),
        game.turn,
        game.consecutive_zeros,
        game.over,
    )
    direction, placements = placements_from_word(game.board, "8H", "QQ")
    with pytest.raises(IllegalMove):
        game.apply(Move(kind="play", placements=tuple(placements), direction=direction))
    after = (
        game.board.render(),
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        len(game.bag),
        list(game.scores),
        game.turn,
        game.consecutive_zeros,
        game.over,
    )
    assert after == snapshot


def test_save_roundtrip_preserves_the_position():
    game = Game.new(WORDS, seed=9)
    game.apply(Move(kind="pass"))
    restored = Game.from_dict(game.to_dict())
    assert restored.scores == game.scores
    assert restored.turn == game.turn
    assert [tile.token() for tile in restored.bag] == [tile.token() for tile in game.bag]
    assert restored.board.render() == game.board.render()
    again = restored.rng.random()
    fresh = Game.from_dict(game.to_dict())
    assert fresh.rng.random() == again


def test_public_view_has_no_opponent_rack_field():
    assert "opponent_rack" not in PublicView.__dataclass_fields__
    game = Game.new(WORDS, seed=2)
    view = game.public_view()
    assert sum(view.unseen.values()) == len(game.bag) + len(game.racks[1])
    assert view.rack == tuple(game.racks[0])


def _ending_position(mode: str) -> Game:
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
