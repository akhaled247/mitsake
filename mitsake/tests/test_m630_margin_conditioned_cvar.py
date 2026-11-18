from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.search_diagnostics import aggregate_search_diagnostics
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile


def _view(scores: tuple[int, int]) -> PublicView:
    lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    return PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=scores,
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _agent() -> SearchAgent:
    return SearchAgent(
        seed=630,
        candidates=2,
        trials=32,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        depth2_objective="margin_cvar25",
    )


def test_margin_cvar25_requires_eligible_depth2_sampling():
    with pytest.raises(ValueError, match="at least 16 trials"):
        SearchAgent(seed=1, rollout_depth=2, trials=8, depth2_objective="margin_cvar25")


@pytest.mark.parametrize(
    ("scores", "expected_band", "active_field"),
    [
        ((100, 0), 1, "cvar_lower_active"),
        ((0, 100), -1, "cvar_upper_active"),
        ((0, 0), 2, None),
    ],
)
def test_native_margin_cvar25_uses_only_the_preregistered_public_state_band(
    scores: tuple[int, int], expected_band: int, active_field: str | None
):
    pytest.importorskip("scrabble_native")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    agent = _agent()
    stats = SearchStats()
    assert native_search_choose_depth2(_view(scores), agent, stats=stats) is not None
    assert stats.cvar_state_band == expected_band
    if active_field is None:
        assert not stats.cvar_active
        assert not stats.cvar_lower_active
        assert not stats.cvar_upper_active
        assert not stats.cvar_mean_fallback
    else:
        assert getattr(stats, active_field) == stats.cvar_active
        assert stats.cvar_active or stats.cvar_mean_fallback


def test_panel_aggregation_preserves_state_band_and_directional_activation():
    result = aggregate_search_diagnostics(
        [
            {
                "search_decisions": 4,
                "cvar_active_decisions": 2,
                "cvar_eligible_candidates": 8,
                "cvar_mean_fallback_decisions": 1,
                "cvar_state_band_decisions": {"lead": 1, "deficit": 2, "parity": 1},
                "cvar_lower_active_decisions": 1,
                "cvar_upper_active_decisions": 1,
            }
        ]
    )
    assert result["cvar_state_band_decisions"] == {"lead": 1, "deficit": 2, "parity": 1}
    assert result["cvar_active_decisions"] == 2
    assert result["cvar_mean_fallback_decisions"] == 1
    assert result["cvar_lower_active_decisions"] == 1
    assert result["cvar_upper_active_decisions"] == 1

