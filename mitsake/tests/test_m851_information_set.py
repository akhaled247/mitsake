from __future__ import annotations

import random
from collections import Counter
from types import SimpleNamespace

import pytest

from scrabble_engine.m851_information_set import (
    InformationSetTable,
    information_state_key,
    sample_hidden_rack,
)
from scrabble_engine.tiles import Tile


def make_view(**changes):
    grid = [[None for _ in range(15)] for _ in range(15)]
    grid[7][7] = Tile("A")
    fields = {
        "board": SimpleNamespace(grid=grid),
        "rack": (Tile("A"), Tile("?", True), Tile("E")),
        "unseen": Counter({"A": 3, "E": 2, "?": 1}),
        "opponent_rack_size": 2,
        "bag_count": 4,
        "scores": (21, 17),
        "player": 0,
        "endgame_mode": "wespa_double",
        "consecutive_zeros": 0,
        # Deliberately hidden-world data must not appear in the key.
        "hidden_opponent_rack": ("A", "E"),
    }
    fields.update(changes)
    return SimpleNamespace(**fields)


def test_hidden_rack_bag_partitions_share_node_and_statistics():
    first = make_view(hidden_opponent_rack=("A", "E"))
    second = make_view(hidden_opponent_rack=("?", "A"))
    table = InformationSetTable()
    node_a = table.node_for(first, ("PLAY_A", "PLAY_E"))
    node_a.update("PLAY_A", 0.75)
    node_b = table.node_for(second, ("PLAY_A", "PLAY_E"))
    assert information_state_key(first) == information_state_key(second)
    assert node_a is node_b
    assert node_b.visits == {"PLAY_A": 1, "PLAY_E": 0}


@pytest.mark.parametrize(
    "change",
    [
        {"rack": (Tile("E"),)},
        {"scores": (22, 17)},
        {"player": 1},
        {"opponent_rack_size": 3, "bag_count": 3},
        {"bag_count": 3, "unseen": Counter({"A": 3, "E": 1, "?": 1})},
        {"consecutive_zeros": 1},
        {"endgame_mode": "transfer"},
    ],
)
def test_observable_information_changes_key(change):
    original = make_view()
    changed = make_view(**change)
    assert information_state_key(original) != information_state_key(changed)


def test_board_and_placed_blank_identity_are_in_key():
    original = make_view()
    changed = make_view()
    changed.board.grid[7][8] = Tile("T")
    assert information_state_key(original) != information_state_key(changed)
    blank = make_view()
    blank.board.grid[7][7] = Tile("A", True)
    assert information_state_key(original) != information_state_key(blank)


def test_hidden_rack_sampler_is_without_replacement_and_replayable():
    unseen = Counter({"A": 3, "E": 2, "?": 1})
    rack_a, bag_a = sample_hidden_rack(unseen, 2, random.Random(85101))
    rack_b, bag_b = sample_hidden_rack(unseen, 2, random.Random(85101))
    assert (rack_a, bag_a) == (rack_b, bag_b)
    assert rack_a + bag_a == unseen
    assert sum(rack_a.values()) == 2
    assert all(rack_a[token] <= unseen[token] for token in unseen)


def test_information_table_rejects_action_support_conflict_and_ucb_shares_updates():
    table = InformationSetTable()
    node = table.node_for(make_view(), ("A", "B"))
    assert node.select_ucb() == "A"
    node.update("A", 0.25)
    assert node.select_ucb() == "B"
    node.update("B", 0.5)
    assert node.visits == {"A": 1, "B": 1}
    with pytest.raises(ValueError, match="different legal action list"):
        table.node_for(make_view(), ("B", "A"))
    with pytest.raises(ValueError, match="different legal action list"):
        table.node_for(make_view(), ("A",))


def test_public_unseen_count_must_match_visible_rack_and_bag_sizes():
    broken = make_view(unseen=Counter({"A": 2}))
    with pytest.raises(ValueError, match="public unseen count"):
        information_state_key(broken)
