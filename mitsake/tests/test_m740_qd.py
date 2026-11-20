from __future__ import annotations

import pytest

from scrabble_engine.m740_qd import (
    MAPElitesArchive,
    QuotaBoundedCapture,
    RootCandidate,
    root_descriptor,
    select_heldout_pairs,
)


def test_descriptors_match_fixed_twenty_four_cell_grid():
    assert root_descriptor(bag_count=1, hidden_world_count=8,
                           legal_play_count=12, board_occupancy=35) == (0, 0, 0, 0)
    assert root_descriptor(bag_count=2, hidden_world_count=32,
                           legal_play_count=120, board_occupancy=36) == (1, 1, 2, 1)
    with pytest.raises(ValueError):
        root_descriptor(bag_count=3, hidden_world_count=8,
                        legal_play_count=12, board_occupancy=0)


def test_hard_per_stratum_quota_never_overcaptures_and_stops_immediately():
    capture = QuotaBoundedCapture()
    results = []
    for index in range(100):
        descriptor = (0, 0, 0, 0)
        results.append(capture.offer(
            root_id=(7400201 + index, 0, 1), bag_count=1,
            descriptor=descriptor, public_state={"acting_rack_before": ["A"]},
        ))
    assert capture.counts == {1: 40, 2: 0}
    assert results[:20] == ["CAPTURED_DEVELOPMENT"] * 20
    assert results[20:40] == ["CAPTURED_HELDOUT"] * 20
    assert results[40:] == ["SKIP_STRATUM_FULL"] * 60

    for index in range(100):
        descriptor = (1, 0, 0, 0)
        results.append(capture.offer(
            root_id=(7400401 + index, 0, 1), bag_count=2,
            descriptor=descriptor, public_state={"acting_rack_before": ["E"]},
        ))
        if capture.complete:
            break
    assert capture.counts == {1: 40, 2: 40}
    assert len(capture.roots) == 80
    assert results[-1] == "CAPTURED_HELDOUT"
    assert capture.offer(root_id=(9999999, 0, 1), bag_count=1,
                         descriptor=(0, 0, 0, 0), public_state={}) == "STOP_COMPLETE"
    assert capture.counts == {1: 40, 2: 40}


def test_forbidden_private_information_is_rejected_recursively():
    capture = QuotaBoundedCapture()
    with pytest.raises(ValueError, match="private-information"):
        capture.offer(root_id=(7400201, 0, 1), bag_count=1,
                      descriptor=(0, 0, 0, 0),
                      public_state={"history": [{"opponent_rack_before": "ABCDEFG"}]})


def test_archive_accepts_development_only_and_uses_stable_ties():
    cell = (0, 0, 0, 0)
    archive = MAPElitesArchive()
    a = RootCandidate((1, 0, 2), cell, "development", 2.0, {"state": "a"})
    b = RootCandidate((1, 0, 1), cell, "development", 2.0, {"state": "b"})
    assert archive.offer(a)
    assert archive.offer(b)
    assert archive.cells[cell] == b
    heldout = RootCandidate((2, 0, 1), cell, "heldout", None, {"state": "control"})
    with pytest.raises(ValueError, match="development"):
        archive.offer(heldout)


def test_pairs_use_only_heldout_same_cell_controls_deterministically():
    archive = MAPElitesArchive()
    heldout = []
    root = 0
    for bag in range(2):
        for worlds in range(2):
            for branch in range(3):
                for occupancy in range(2):
                    cell = (bag, worlds, branch, occupancy)
                    archive.offer(RootCandidate((1, 0, root), cell, "development",
                                                0.5 + root / 100, {"split": "dev"}))
                    root += 1
                    heldout.append(RootCandidate((2, 0, root), cell, "heldout", None,
                                                 {"split": "heldout"}))
                    root += 1
    pairs = select_heldout_pairs(archive, heldout, seed=7401901)
    repeat = select_heldout_pairs(archive, heldout, seed=7401901)
    assert pairs == repeat
    assert len(pairs) == 24
    assert all(elite.split == "development" and elite.pilot_regret is not None for elite, _ in pairs)
    assert all(control.split == "heldout" and control.pilot_regret is None for _, control in pairs)
    assert all(elite.descriptor == control.descriptor for elite, control in pairs)
