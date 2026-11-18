from collections import Counter
from fractions import Fraction

from scrabble_engine.board import Board
from scrabble_engine.exact_rack_belief import exact_action_conditioned_belief
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_softmax_action_probabilities,
    native_softmax_action_probabilities_streaming,
)
from scrabble_engine.tiles import Tile


def test_native_streaming_softmax_matches_materialized_rack_batch():
    lexicon = Lexicon(["AT", "TA", "AA", "ATE", "EAT", "TEA", "CAT", "ACT", "TAT"])
    board = Board()
    racks = [
        [Tile("A"), Tile("T")],
        [Tile("A"), Tile("A"), Tile("T")],
        [Tile("A"), Tile("T"), Tile("?", True)],
        [Tile("C"), Tile("A"), Tile("T")],
    ]
    observed = generate_plays(board, racks[0], lexicon)[0]
    full = native_softmax_action_probabilities(board, racks, observed, lexicon, 6.0)
    streaming = native_softmax_action_probabilities_streaming(
        board, racks, observed, lexicon, 6.0
    )
    assert [count for _, count in full] == [count for _, count in streaming]
    assert all(abs(a - b) <= 1e-12 for (a, _), (b, _) in zip(full, streaming))

    support_racks = [[Tile("A"), Tile("T")], [Tile("B"), Tile("T")]]
    full_support = native_softmax_action_probabilities(
        board, support_racks, observed, lexicon, 6.0
    )
    streaming_support = native_softmax_action_probabilities_streaming(
        board, support_racks, observed, lexicon, 6.0
    )
    assert full_support[1][0] == streaming_support[1][0] == 0.0
    assert [count for _, count in full_support] == [count for _, count in streaming_support]
    full_likelihoods = {
        ("A", "T"): full_support[0][0],
        ("B", "T"): full_support[1][0],
    }
    stream_likelihoods = {
        ("A", "T"): streaming_support[0][0],
        ("B", "T"): streaming_support[1][0],
    }
    common = dict(
        remaining_pool=Counter({"A": 1, "B": 1}),
        played=Counter({"T": 1}),
        old_rack_size=2,
        refill_count=0,
    )
    full_belief = exact_action_conditioned_belief(
        **common, action_likelihood=full_likelihoods
    )
    streaming_belief = exact_action_conditioned_belief(
        **common, action_likelihood=stream_likelihoods
    )
    assert dict(full_belief.probabilities) == dict(streaming_belief.probabilities)
    assert dict(full_belief.probabilities) == {
        ("A",): Fraction(1, 1)
    }
