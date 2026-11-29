from __future__ import annotations

import json
import sys
from types import SimpleNamespace

import pytest

from scripts import m855_ismcts_transfer_worker as worker


def reservation():
    return {
        "experiment_id": "M-855",
        "status": "LOCAL_SEEDS_RESERVED_NOT_INVOKED",
        "seed_first": 8550101,
        "seed_last": 8550132,
    }


def test_seed_binding_requires_exact_experiment_and_range():
    worker.validate_seed_binding(reservation(), "M-855", 8550101, 8550132)
    with pytest.raises(ValueError, match="does not match reservation"):
        worker.validate_seed_binding(reservation(), "M-855", 8530101, 8530132)
    with pytest.raises(ValueError, match="does not match reservation"):
        worker.validate_seed_binding(reservation(), "M-854", 8550101, 8550132)


def test_cli_rejects_seed_mismatch_before_lexicon_or_game_creation(tmp_path, monkeypatch):
    path = tmp_path / "reservation.json"
    path.write_text(json.dumps(reservation()), encoding="utf-8")
    game_calls = []
    lexicon_calls = []
    monkeypatch.setattr(worker.Game, "new", lambda *a, **k: game_calls.append((a, k)))
    monkeypatch.setattr(worker, "default_lexicon_path", lambda: lexicon_calls.append(True))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "m855_ismcts_transfer_worker.py",
            "--phase", "capture",
            "--experiment-id", "M-855",
            "--seed-reservation", str(path),
            "--seed-first", "8530101",
            "--seed-last", "8530132",
            "--output-dir", str(tmp_path / "output"),
        ],
    )
    with pytest.raises(ValueError, match="does not match reservation"):
        worker.main()
    assert game_calls == []
    assert lexicon_calls == []
    assert not (tmp_path / "output").exists()


def test_capture_predicate_uses_loop_ply():
    game = SimpleNamespace(
        over=False,
        turn=0,
        bag=[object() for _ in range(20)],
        racks=[[object() for _ in range(7)], [object() for _ in range(7)]],
    )
    assert worker.root_eligible(game, object(), play_count=12, ply=4)
    assert not worker.root_eligible(game, object(), play_count=12, ply=3)
