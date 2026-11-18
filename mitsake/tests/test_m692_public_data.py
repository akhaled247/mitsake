from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import (
    assert_public_row, deserialize_move, deserialize_view, public_transition_hash,
    serialize_move, serialize_view,
)
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scripts.m692_collect_public import PublicProbe
from scripts.m692_release_labels import _coverage_preflight
from scripts.m692_score import _brier


@pytest.fixture(scope="module")
def lexicon():
    return get_cached_lexicon(default_lexicon_path())


def test_public_view_roundtrip_exposes_only_public_hidden_tile_sum(lexicon):
    game = Game.new(lexicon, seed=0)
    view = game.public_view(game.turn)
    data = serialize_view(view)
    restored = deserialize_view(data, lexicon)
    assert serialize_view(restored) == data
    assert sum(restored.unseen.values()) == restored.opponent_rack_size + restored.bag_count
    assert not {"opponent_rack", "ordered_bag", "bag_order"}.intersection(data)


def test_public_view_deserializer_rejects_hidden_rack_fields(lexicon):
    game = Game.new(lexicon, seed=1)
    data = serialize_view(game.public_view(game.turn))
    data["opponent_rack"] = ["A"]
    with pytest.raises(ValueError, match="hidden-state"):
        deserialize_view(data, lexicon)


def test_public_transition_identity_is_stable_and_hidden_fields_are_rejected(lexicon):
    game = Game.new(lexicon, seed=2)
    view = serialize_view(game.public_view(game.turn))
    move = Move(kind="play", placements=(Placement(7, 7, "A", False),))
    current = dict(view)
    current["bag_count"] = 3
    current["opponent_rack_size"] = 7
    remaining = 10
    unseen = {}
    for token, count in sorted(view["unseen"].items()):
        take = min(remaining, int(count))
        if take:
            unseen[token] = take
            remaining -= take
        if remaining == 0:
            break
    assert remaining == 0
    current["unseen"] = unseen
    row = {
        "source_seed": 9, "turn_index": 10, "observer_seat": 0,
        "previous_view": view, "previous_move": serialize_move(move),
        "current_view": current,
    }
    row["current_view"]["player"] = 0
    row["current_view"]["rack"] = list(view["rack"])
    row["root_sha256"] = public_transition_hash(row)
    assert_public_row(row)
    assert public_transition_hash(row) == row["root_sha256"]
    with pytest.raises(ValueError, match="hidden-state"):
        assert_public_row({**row, "hidden_rack": ["A"]})


def test_move_serialization_preserves_play_placements_and_rejects_nonplay():
    move = Move(kind="play", placements=(
        Placement(7, 7, "A", False), Placement(7, 8, "E", True),
    ))
    restored = deserialize_move(serialize_move(move))
    assert restored.placement_key() == move.placement_key()
    with pytest.raises(ValueError, match="observed play"):
        serialize_move(Move(kind="pass"))


def test_collector_probe_has_no_reference_to_hidden_game_state():
    agent = PublicProbe(seat=0, source_seed=0, selected=set(), rows=[])
    assert not hasattr(agent, "game")
    assert not hasattr(agent, "hidden_rack")
    assert not hasattr(agent, "bag")


def test_label_gate_requires_coverage_and_twenty_complete_pairs():
    good = [{"exact": {"status": "PASS", "elapsed_ms": 900.0},
             "particle": {"status": "PASS"}} for _ in range(30)]
    good += [{"exact": {"status": "TIMEOUT"}, "particle": {"status": "PASS"}}
             for _ in range(10)]
    assert _coverage_preflight(good) == (30, 40, 30)
    with pytest.raises(RuntimeError, match="coverage/paired-group"):
        _coverage_preflight(good[:28] + [
            {"exact": {"status": "TIMEOUT"}, "particle": {"status": "PASS"}}
            for _ in range(12)
        ])


def test_label_gate_holds_labels_if_exact_hard_cap_is_exceeded():
    rows = [{"exact": {"status": "PASS", "elapsed_ms": 2100.0},
             "particle": {"status": "PASS"}} for _ in range(20)]
    with pytest.raises(RuntimeError, match="hard maximum"):
        _coverage_preflight(rows)


def test_m692_brier_uses_frozen_divide_by_27_scale():
    p = [0.0] * 27
    q = [0.0] * 27
    p[0] = q[0] = 1.0
    p[1] = 0.1
    p[0] = 0.9
    assert _brier(p, q) == pytest.approx(2 * 0.1 ** 2 / 27)
