from __future__ import annotations

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m689_support_search import (
    M689ProgressiveMCTS, M689PublicSearchAgent, ProgressiveNode, native_equity_support,
)
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.evaluate import equity


def test_native_topk_static_equity_matches_reference_value_order_on_fixtures():
    lexicon = get_cached_lexicon(default_lexicon_path())
    for seed, target_plies in ((6891001, 0), (6891002, 2), (6891003, 4), (6891004, 8)):
        game = Game.new(lexicon, seed=seed)
        for ply in range(target_plies):
            from scrabble_engine.agents import RandomAgent
            game.apply(RandomAgent(seed=seed * 10 + ply).choose(game.public_view(game.turn)))
            if game.over:
                break
        rack = game.racks[game.turn]
        full = generate_plays(game.board, rack, lexicon)
        reference = sorted(
            full,
            key=lambda move: (equity(game.board, rack, move, lexicon_name=lexicon.name),
                              move.score, tie_key(move)),
            reverse=True,
        )
        for count in (4, 8):
            native_first = native_equity_support(game, count)
            native_repeat = native_equity_support(game, count)
            assert native_first == native_repeat
            assert len(native_first) == min(count, len(reference))
            legal_keys = {move.placement_key() for move in full}
            assert all(move.placement_key() in legal_keys for move in native_first)
            native_values = [equity(game.board, rack, move, lexicon_name=lexicon.name)
                             for move in native_first]
            reference_values = [equity(game.board, rack, move, lexicon_name=lexicon.name)
                                for move in reference[:count]]
            assert len(native_values) == len(reference_values)
            assert all(abs(a - b) <= 1e-9 for a, b in zip(native_values, reference_values))


def test_progressive_widening_uses_registered_visit_schedule():
    game = Game.new(get_cached_lexicon(default_lexicon_path()), seed=6891005)
    moves = tuple(generate_plays(game.board, game.racks[game.turn], game.lexicon)[:9])
    assert len(moves) >= 8
    node = ProgressiveNode(moves)
    tree = M689ProgressiveMCTS(game.turn)
    expected = {0: 1, 1: 2, 4: 3, 9: 4, 16: 5, 25: 6, 36: 7, 49: 8}
    for visits, active in expected.items():
        node.visits = visits
        assert tree.active_count(node, progressive=True) == active
        assert tree.active_count(node, progressive=False) == len(moves)


def test_m689_agent_returns_legal_move_and_runs_bounded_simulations():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6891006)
    agent = M689PublicSearchAgent(game, seed=17, budget_ms=5000, max_simulations=3)
    move = agent.choose(game.public_view(game.turn))
    legal_keys = {candidate.placement_key()
                  for candidate in generate_plays(game.board, game.racks[game.turn], lexicon)}
    assert move.placement_key() in legal_keys
    assert agent.m689_simulations_by_decision == [3]
    game.apply(move)
    game.assert_tile_invariant()
