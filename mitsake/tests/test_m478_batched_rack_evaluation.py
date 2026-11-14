from __future__ import annotations

import pytest


def test_batched_max_score_and_candidate_values_match_scalar_reference():
    pytest.importorskip("scrabble_native")
    from test_observed_play_posterior import _transition_views
    from scrabble_engine.agents import (
        _rollout_trial_value,
        evaluate_candidates_on_racks,
    )
    from scrabble_engine.native_bridge import (
        native_max_play_score,
        native_max_play_score_batch,
        native_rank_search_candidates,
    )
    from scrabble_engine.search_stats import SearchStats
    from scrabble_engine.tiles import Tile

    previous, own_move, view = _transition_views()
    candidates = native_rank_search_candidates(
        view, candidates=3, candidate_pool="equity_score_union"
    )
    racks = [
        [Tile("E"), Tile("R")],
        [Tile("E"), Tile("O")],
        [Tile("R"), Tile("O")],
    ]
    for candidate in candidates[:2]:
        after = view.board.copy()
        for placement in candidate.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        batch = native_max_play_score_batch(after, racks, view.lexicon)
        scalar = [native_max_play_score(after, rack, view.lexicon) for rack in racks]
        assert batch == scalar

    batched_values = evaluate_candidates_on_racks(
        view, candidates[:2], racks, reply_eval="max_score", rollout_utility="legacy"
    )
    scalar_values = []
    for candidate in candidates[:2]:
        after = view.board.copy()
        for placement in candidate.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        trial_values = [
            _rollout_trial_value(
                view, candidate, after, rack,
                reply_eval="max_score", rollout_utility="legacy", stats=SearchStats(),
            )
            for rack in racks
        ]
        scalar_values.append(sum(trial_values) / len(trial_values))
    assert batched_values == pytest.approx(scalar_values)
