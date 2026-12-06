from __future__ import annotations

import hashlib

import pytest

from scripts.m941_bagless_value_diagnostic import move_id, verify_extension_identity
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
