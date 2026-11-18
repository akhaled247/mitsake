import json
from pathlib import Path

import pytest

from scrabble_engine.research_fileio import (
    atomic_replace_with_retry,
    atomic_write_json,
    read_json_shared,
)


def test_atomic_replace_retries_transient_permission_error(tmp_path: Path):
    source = tmp_path / "new.json"
    destination = tmp_path / "state.json"
    source.write_text('{"ok":true}\n', encoding="utf-8")
    destination.write_text('{"ok":false}\n', encoding="utf-8")
    calls = 0
    delays = []

    def replace(src, dst):
        nonlocal calls
        calls += 1
        if calls < 3:
            raise PermissionError("injected sharing violation")
        import os
        os.replace(src, dst)

    atomic_replace_with_retry(
        source, destination, attempts=4, initial_delay_seconds=0.01,
        replace=replace, sleep=delays.append,
    )

    assert calls == 3
    assert delays == [0.01, 0.02]
    assert json.loads(destination.read_text(encoding="utf-8")) == {"ok": True}


def test_atomic_replace_stops_after_bounded_attempts(tmp_path: Path):
    calls = 0

    def denied(_source, _destination):
        nonlocal calls
        calls += 1
        raise PermissionError("injected sharing violation")

    with pytest.raises(PermissionError, match="injected"):
        atomic_replace_with_retry(
            tmp_path / "new", tmp_path / "old", attempts=3,
            initial_delay_seconds=0, replace=denied, sleep=lambda _delay: None,
        )
    assert calls == 3


def test_atomic_json_writer_and_shared_reader_round_trip(tmp_path: Path):
    path = tmp_path / "state.json"
    atomic_write_json(path, {"status": "RUNNING", "count": 1})
    assert read_json_shared(path) == {"count": 1, "status": "RUNNING"}


def test_atomic_replace_rejects_invalid_retry_configuration(tmp_path: Path):
    with pytest.raises(ValueError):
        atomic_replace_with_retry(tmp_path / "new", tmp_path / "old", attempts=0)
