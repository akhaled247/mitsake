from scrabble_engine.m727_data import (
    attach_sealed_rack,
    reconstruct_roots,
    split_public_and_sealed,
)


def _event(turn, actor, *, view=None, move=None, rack=None):
    row = {
        "seed": 7270501,
        "game_index": 0,
        "turn_index": turn,
        "player": turn % 2,
        "search_seat": 0,
        "agent_id": actor,
        "move_kind": "play",
        "move_notation": "TEST",
        "move_words": ["TEST"],
        "move_score": 10,
        "board_before": [],
        "board_after": [],
        "bag_count_before": 80,
        "bag_count_after": 70,
        "scores_before": [0, 0],
        "scores_after": [10, 0],
    }
    if view is not None:
        row["public_view_before"] = view
        row["move_before"] = move
    if rack is not None:
        row["acting_rack_before"] = rack
    return row


def test_public_and_sealed_streams_pair_next_opponent_rack_to_search_root():
    view0 = {"board": [], "rack": ["A"], "unseen": {"B": 1}}
    view2 = {"board": [], "rack": ["C"], "unseen": {"D": 1}}
    move = {"kind": "play", "placements": [{"row": 7, "col": 7, "letter": "A", "is_blank": False}]}
    events = [
        _event(0, "search", view=view0, move=move),
        _event(1, "macondo-hasty", rack="ABCDEFG"),
        _event(2, "search", view=view2, move=move),
        _event(3, "macondo-hasty", rack="HIJKLMN"),
    ]

    public, sealed = split_public_and_sealed(events)
    roots = reconstruct_roots(public)
    assert len(roots) == 1
    assert roots[0]["profile"] == "macondo-hasty"
    assert roots[0]["previous_view"] == view0
    assert roots[0]["current_view"] == view2
    assert all("acting_rack_before" not in row for row in public)
    assert sealed == [
        {"root_key": [7270501, 0, 0], "rack": "ABCDEFG"},
        {"root_key": [7270501, 0, 2], "rack": "HIJKLMN"},
    ]
    joined = attach_sealed_rack(roots[0], {
        (7270501, 0, 2): "HIJKLMN",
    })
    assert joined["actual_opponent_rack"] == "HIJKLMN"
    assert "actual_opponent_rack" not in roots[0]
