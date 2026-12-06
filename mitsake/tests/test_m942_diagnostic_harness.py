from __future__ import annotations

import hashlib

import pytest

from scripts.m942_bagless_value_diagnostic import move_id, verify_extension_identity
from scripts.m942_locked_analysis import exact_terminal_value_matches
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement


def test_move_id_uses_direction_and_canonical_placements():
    first = Move(
        kind="play",
        placements=(Placement(7, 7, "A"), Placement(7, 8, "T", True)),
        direction="H",
    )
    reordered = Move(
        kind="play",
        placements=(Placement(7, 8, "T", True), Placement(7, 7, "A")),
        direction="H",
    )
    vertical = Move(
        kind="play",
        placements=first.placements,
        direction="V",
    )

    assert move_id(first) == move_id(reordered)
    assert move_id(first) != move_id(vertical)


def test_loaded_extension_identity_must_match_expected_hash(tmp_path):
    extension = tmp_path / "native.so"
    extension.write_bytes(b"frozen native extension")
    expected = hashlib.sha256(extension.read_bytes()).hexdigest()

    assert verify_extension_identity(extension, expected) == expected
    with pytest.raises(RuntimeError, match="loaded native extension mismatch"):
        verify_extension_identity(extension, "0" * 64)


def test_exact_terminal_oracle_uses_root_score_and_twice_opponent_rack_value():
    assert exact_terminal_value_matches(47.0, 31.0, 8.0)
    assert not exact_terminal_value_matches(46.999, 31.0, 8.0)
