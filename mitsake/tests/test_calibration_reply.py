"""M-208 reply-ply calibration helpers."""

from scrabble_engine.calibration_reply import (
    ReplyPlyLabels,
    aggregate_reply_metrics,
    stub_blend_match_fraction,
)


def test_stub_blend_match_fraction():
    assert stub_blend_match_fraction(True, True, 0.5) == 1.0
    assert stub_blend_match_fraction(True, False, 0.25) == 0.25
    assert stub_blend_match_fraction(False, True, 0.25) == 0.75
    assert stub_blend_match_fraction(False, False, 1.0) == 0.0


def test_aggregate_reply_metrics_picks_smaller_weight_on_tie():
    rows = [{"chosen": {"notation": "A"}, "macondo_reply": {"notation": "B"}}]
    labels = [
        ReplyPlyLabels("B", "B", "B", True, True),
    ]
    summary = aggregate_reply_metrics(rows, labels)
    assert summary["rollout_max_score_reply_match_rate"] == 1.0
    assert summary["proposed_search_depth2_macondo_reply_weight"] == 0.0

    labels2 = [
        ReplyPlyLabels("X", "B", "B", False, True),
    ]
    summary2 = aggregate_reply_metrics(rows, labels2)
    assert summary2["rollout_max_equity_reply_match_rate"] == 1.0
    assert summary2["proposed_search_depth2_macondo_reply_weight"] == 1.0
