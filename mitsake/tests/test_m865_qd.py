from scrabble_engine.m865_qd import (
    check_eligibility, event_record, feasibility_reached, root_descriptor,
)


def test_descriptor_cells_and_boundaries():
    assert root_descriptor(bag_count=1, hidden_world_count=8,
                           legal_play_count=32, board_occupancy=35) == (0, 0, 0, 0)
    assert root_descriptor(bag_count=2, hidden_world_count=9,
                           legal_play_count=65, board_occupancy=36) == (1, 1, 2, 1)


def test_eligibility_rejects_outside_registered_domain():
    assert not check_eligibility(bag_count=0, rack_sizes=(7, 7),
                                 hidden_world_count=4, legal_play_count=20,
                                 board_occupancy=50).eligible
    assert not check_eligibility(bag_count=1, rack_sizes=(7, 6),
                                 hidden_world_count=4, legal_play_count=20,
                                 board_occupancy=50).eligible
    assert check_eligibility(bag_count=1, rack_sizes=(7, 7),
                             hidden_world_count=4, legal_play_count=20,
                             board_occupancy=50).eligible


def test_feasibility_requires_sixteen_cells_in_both_partitions():
    even = {(i // 12, (i // 6) % 2, (i // 2) % 3, i % 2) for i in range(16)}
    odd = set(even)
    assert feasibility_reached({0: even, 1: odd})
    assert not feasibility_reached({0: even, 1: set(sorted(even)[:15])})


def test_event_record_contains_only_registered_public_metadata():
    eligible = check_eligibility(bag_count=2, rack_sizes=(7, 7),
                                 hidden_world_count=12, legal_play_count=50,
                                 board_occupancy=47)
    row = event_record(8651002, 1, 44, eligible)
    assert set(row) == {"seed", "game_index", "turn_index", "eligible", "descriptor", "reason"}
    assert row["descriptor"] == [1, 1, 1, 1]
    assert not ({"board", "rack", "unseen", "opponent_rack", "actions", "value"} & row.keys())
