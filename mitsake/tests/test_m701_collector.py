from scripts.m701_collect_costs import SEEDS, expected_candidate_root_ids
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement


def test_candidate_root_id_encoder_matches_native_letter_index_format():
    move = Move(kind="play", placements=(
        Placement(7, 8, "B", True),
        Placement(7, 7, "A", False),
    ))
    assert expected_candidate_root_ids([move]) == [
        "[(7, 7, 0, false), (7, 8, 1, true)]"
    ]


def test_retry_collector_uses_fresh_twenty_seed_frame():
    assert SEEDS == list(range(7010301, 7010321))
