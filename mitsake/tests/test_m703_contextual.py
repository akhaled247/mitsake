from scripts.m703_contextual import (
    bounded, context, evaluate, rank_fraction, random_tree,
)
import random


def test_m703_context_routing_boundaries():
    assert [context(n) for n in range(2, 7)] == ["small", "small", "small", "large", "large"]


def test_m703_average_tie_rank_fraction():
    assert rank_fraction([1.0, 2.0, 3.0]) == [-1.0, 0.0, 1.0]
    assert rank_fraction([1.0, 1.0, 2.0]) == [-0.5, -0.5, 1.0]
    assert rank_fraction([2.0, 2.0, 2.0]) == [0.0, 0.0, 0.0]


def test_m703_partial_pool_blend_preserves_fixed_weight():
    global_rank = rank_fraction([0.1, 0.5, 0.4])
    expert_rank = rank_fraction([0.7, 0.2, 0.4])
    blended = [g + 0.25 * e for g, e in zip(global_rank, expert_rank)]
    assert max(range(3), key=blended.__getitem__) == 1


def test_m703_program_arithmetic_and_deterministic_bounded_tree():
    assert evaluate(["div", "equity", 0.0], {"equity": 4.0}) == 4.0
    a, b = random_tree(random.Random(7035)), random_tree(random.Random(7035))
    assert a == b and bounded(a)


def test_m703_features_are_finite_on_seed_free_fixture():
    import math
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
    from scrabble_engine.moves import generate_plays
    from scripts.m703_contextual import _features
    lex = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lex, seed=7039001)
    plays = generate_plays(game.board, game.racks[game.turn], lex)
    assert plays
    features = [_features(game, move) for move in plays[:12]]
    assert all(len(row) == 10 and all(math.isfinite(v) for v in row.values()) for row in features)

