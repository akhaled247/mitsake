from pathlib import Path

from scripts.m392_execution_watchdog import ROOT_INDICES, WORKER, _absolute_worker_paths


def test_m392_uses_fresh_root_indices_and_absolute_worker_artifacts(tmp_path: Path):
    assert ROOT_INDICES == tuple(range(8, 18))
    row, result, events = _absolute_worker_paths(tmp_path, 8)
    assert str(WORKER).startswith(str(Path.cwd().resolve().parents[0]))
    assert row.is_absolute() and result.is_absolute() and events.is_absolute()
    assert result.name == "M-392_root_08_timing.json"
    assert events.name == "M-392_root_08_events.jsonl"
