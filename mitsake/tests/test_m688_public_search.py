from __future__ import annotations

from scrabble_engine.endgame import _clone_for_search
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_rollout import physical_assignment
from scrabble_engine.m688_public_search import M688PublicSearchAgent, _public_template
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def test_public_template_reconstructs_visible_state_and_conserves_tiles():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6880001)
    view = game.public_view(game.turn)
    from scrabble_engine.m688_public_search import _public_row

    template = _public_template(_public_row(game, view), lexicon)
    assert template.turn == view.player
    assert template.scores == list(view.scores)
    assert tuple(sorted(tile.token() for tile in template.racks[view.player])) == tuple(
        sorted(tile.token() for tile in view.rack)
    )
    template.assert_tile_invariant()


def test_hidden_world_assignment_does_not_change_public_search_choice():
    lexicon = get_cached_lexicon(default_lexicon_path())
    original = Game.new(lexicon, seed=6880002)
    root_player = original.turn
    view = original.public_view(root_player)
    unseen = view.unseen
    assignments = [physical_assignment(unseen, view.opponent_rack_size, seed)
                   for seed in (6880021, 6880022)]
    clones = []
    for rack_tokens, bag_tokens in assignments:
        game = _clone_for_search(original)
        game.racks[1 - root_player] = [_tile(token) for token in rack_tokens]
        game.bag = [_tile(token) for token in reversed(bag_tokens)]
        game.assert_tile_invariant()
        clones.append(game)
    choices = []
    for game in clones:
        agent = M688PublicSearchAgent(game, seed=881, budget_ms=5000, max_simulations=2)
        choices.append(agent.choose(game.public_view(root_player)))
    assert choices[0] == choices[1]
    assert choices[0] in generate_plays(original.board, original.racks[root_player], lexicon)


def test_budgeted_agent_returns_legal_root_move():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6880003)
    agent = M688PublicSearchAgent(game, seed=7, budget_ms=5000, max_simulations=3)
    move = agent.choose(game.public_view(game.turn))
    assert move in generate_plays(game.board, game.racks[game.turn], lexicon)
    assert agent.m688_simulations_by_decision == [3]
    game.apply(move)
    game.assert_tile_invariant()
