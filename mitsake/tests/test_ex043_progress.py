from __future__ import annotations

import json

from scripts.ex043_macondo_panel import _write_progress


def test_progress_records_are_flushed_as_complete_jsonl_rows(tmp_path):
    path = tmp_path / "panel.progress.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        _write_progress(handle, {"record_type": "game_start", "seed": 123})
        _write_progress(handle, {"record_type": "game_complete", "seed": 123, "spread": 7})
        assert handle.tell() > 0

    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert rows == [
        {"record_type": "game_start", "seed": 123},
        {"record_type": "game_complete", "seed": 123, "spread": 7},
    ]
