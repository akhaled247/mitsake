from scripts.m310_candidate_audit import _actual_key, _board, _public_unseen, _select_positions, _rack
from scripts.m310_live_data_audit import _unseen_count
from scripts.m309_live_loss_audit import k_is_valid_search_rack
from scripts.m310_live_data_audit import audit as audit_m310
import json


def test_m310_public_unseen_preserves_blank_tile_identity():
    rows = ["." * 15 for _ in range(15)]
    rows[7] = ".......a......."
    unseen = _public_unseen(rows, _rack("BCDEFG?"))
    assert sum(unseen.values()) == 92
    assert unseen["?"] == 0
    assert unseen["A"] == 9


def test_m310_board_and_live_move_identity_use_board_transition():
    before = ["." * 15 for _ in range(15)]
    after = before.copy()
    after[7] = "......CAT......"
    board = _board(after)
    assert board.tile_count() == 3
    row = {"board_before": before, "board_after": after}
    assert _actual_key(row) == ((7, 6, "C", False), (7, 7, "A", False), (7, 8, "T", False))


def test_m310_position_selection_uses_earliest_turn_in_each_fixed_bin():
    rows = [
        {"turn_index": 11, "bag_count_before": 70},
        {"turn_index": 5, "bag_count_before": 70},
        {"turn_index": 12, "bag_count_before": 45},
        {"turn_index": 13, "bag_count_before": 20},
        {"turn_index": 15, "bag_count_before": 5},
    ]
    assert [row["turn_index"] for row in _select_positions(rows)] == [5, 12, 13, 15]


def test_m310_live_audit_accepts_only_acting_search_seat_rack():
    row = {"agent_id": "search", "search_seat": 1, "rack_sizes_before": [7, 6], "acting_rack_before": "ABCDEF"}
    assert k_is_valid_search_rack(row)
    row["agent_id"] = "macondo-simming"
    assert not k_is_valid_search_rack(row)


def test_m310_unseen_count_is_public_board_plus_acting_rack_complement():
    row = {"board_before": ["." * 15 for _ in range(15)], "acting_rack_before": "ABCDEFG"}
    assert _unseen_count(row) == 93


def test_m310_live_audit_accepts_validated_search_rack_trace(tmp_path):
    board = ["." * 15 for _ in range(15)]
    event = {
        "schema_version": 1,
        "experiment_id": "M-310",
        "seed": 20266169,
        "game_index": 0,
        "turn_index": 0,
        "player": 0,
        "search_seat": 0,
        "agent_id": "search",
        "move_kind": "pass",
        "move_notation": "--",
        "move_score": 0,
        "scores_before": [0, 0],
        "scores_after": [0, 0],
        "bag_count_before": 86,
        "bag_count_after": 86,
        "rack_sizes_before": [7, 7],
        "rack_sizes_after": [7, 7],
        "board_before": board,
        "board_after": board,
        "game_over": True,
        "end_reason": "six_zeros",
        "spread_search_before": 0,
        "spread_search_after": 0,
        "acting_rack_before": "ABCDEFG",
    }
    panel = {
        "scheduled_games": 1,
        "games_detail": [{"seed": 20266169, "scores": [0, 0], "spread_search": 0, "truncated": False}],
    }
    panel_path = tmp_path / "panel.json"
    trace_path = tmp_path / "turns.jsonl"
    panel_path.write_text(json.dumps(panel), encoding="utf-8")
    trace_path.write_text(json.dumps(event) + "\n", encoding="utf-8")
    result = audit_m310(panel_path, trace_path, "M-310")
    assert result["integrity_pass"]
    assert result["summary"]["unseen_multiset_checks_passed"] == 1
