"""Focused tests for M-962 outcome-blind panel telemetry (synthetic records only).

Does not run games, Macondo helpers, matches, benchmarks, or official seeds.
"""

from __future__ import annotations

import io
import json
import math
import sys
from pathlib import Path

import pytest

from scripts import m962_outcome_blind_panel as m962


def _helper_record(**overrides):
    record = {
        "pid": 1,
        "executable": "helper",
        "started_monotonic_ns": 10,
        "ended_monotonic_ns": 20,
        "wall_seconds": 1.25,
        "returncode": 0,
        "timed_out": False,
        "cpu_limit_fired": False,
        "user_cpu_seconds": 0.4,
        "kernel_cpu_seconds": 0.1,
    }
    record.update(overrides)
    return record


def _production_game_diagnostics(by_decision=None):
    """Shape of ``search_agent_game_diagnostics`` after ``row.update(...)``."""
    return {
        "full_decision_wall_ms_by_decision": list(
            [300.0, 500.0] if by_decision is None else by_decision
        ),
    }


def _game_row(**overrides):
    row = {
        "seed": 20299175,
        "spread_search": 17,
        "score_search": 400,
        "score_opponent": 383,
        "wall_seconds": 9.5,
        "macondo_bestplay_wall_ms_total": 12.5,
        "macondo_bestplay_wall_ms_by_decision": [5.0, 7.5],
        "macondo_bestplay_context_errors": ["", ""],
    }
    row.update(_production_game_diagnostics())
    row.update(overrides)
    return row


def test_progress_stdout_keeps_index_and_seed_only():
    live = "game 3/200 seed=20299176 spread=41 wall=12.4s"
    sanitized = m962.sanitize_live_stdout_line(live)
    assert sanitized == "game 3/200 seed=20299176"
    assert "spread" not in sanitized
    assert "wall" not in sanitized
    assert "41" not in sanitized
    assert "12.4" not in sanitized


def test_progress_stdout_does_not_rewrite_final_summary_json():
    summary = json.dumps({"games": 200, "mean_spread": 8.1, "wall_seconds": 100.0}, indent=2)
    assert m962.sanitize_live_stdout_line(summary) == summary
    captured = io.StringIO()
    m962.print_outcome_blind("game 1/2 seed=7 spread=-3 wall=1.0s", file=captured)
    m962.print_outcome_blind(summary, file=captured)
    text = captured.getvalue()
    assert "game 1/2 seed=7\n" in text
    assert "spread=-3" not in text
    assert '"mean_spread": 8.1' in text


def test_attach_valid_synthetic_helper_records():
    records = [_helper_record(), _helper_record(wall_seconds=0.75, user_cpu_seconds=0.2, kernel_cpu_seconds=0.05)]
    row = m962.attach_and_validate_game_telemetry(
        _game_row(),
        records,
        mitsake_process_cpu_seconds=1.5,
    )
    assert row["full_decision_wall_ms_by_decision"] == [300.0, 500.0]
    assert "search_diagnostics" not in row
    assert row["full_decision_wall_ms_total"] == 800.0
    assert row["macondo_bestplay_wall_ms_total"] == 12.5
    assert row["mitsake_process_cpu_seconds"] == 1.5
    assert row["macondo_process_cpu_seconds"] == pytest.approx(0.75)
    assert row["macondo_helper_wall_seconds_total"] == pytest.approx(2.0)
    assert row["macondo_helper_call_count"] == 2
    assert row["macondo_helper_timed_out"] is False
    assert row["macondo_helper_cpu_limit_fired"] is False


def test_attach_sums_top_level_production_by_decision():
    records = [_helper_record(), _helper_record()]
    row = m962.attach_and_validate_game_telemetry(
        _game_row(
            **_production_game_diagnostics([120.5, 80.25, 40.25]),
        ),
        records,
        mitsake_process_cpu_seconds=1.0,
    )
    assert row["full_decision_wall_ms_by_decision"] == [120.5, 80.25, 40.25]
    assert "search_diagnostics" not in row
    assert row["full_decision_wall_ms_total"] == pytest.approx(241.0)


def test_attach_fails_closed_when_top_level_by_decision_absent():
    row = _game_row()
    del row["full_decision_wall_ms_by_decision"]
    with pytest.raises(m962.M962IntegrityError, match="full_decision_wall_ms_by_decision"):
        m962.attach_and_validate_game_telemetry(
            row,
            [_helper_record(), _helper_record()],
            mitsake_process_cpu_seconds=1.0,
        )


def test_attach_fails_closed_on_nested_only_search_diagnostics():
    row = _game_row()
    del row["full_decision_wall_ms_by_decision"]
    row["search_diagnostics"] = {"full_decision_wall_ms_by_decision": [300.0, 500.0]}
    with pytest.raises(m962.M962IntegrityError, match="full_decision_wall_ms_by_decision"):
        m962.attach_and_validate_game_telemetry(
            row,
            [_helper_record(), _helper_record()],
            mitsake_process_cpu_seconds=1.0,
        )


@pytest.mark.parametrize(
    "row_overrides, records, cpu, match",
    [
        ({"full_decision_wall_ms_by_decision": None}, [_helper_record(), _helper_record()], 1.0, "full_decision_wall_ms_by_decision"),
        ({"full_decision_wall_ms_by_decision": []}, [_helper_record(), _helper_record()], 1.0, "full_decision_wall_ms_by_decision"),
        (
            {"full_decision_wall_ms_by_decision": [300.0, float("nan")]},
            [_helper_record(), _helper_record()],
            1.0,
            r"full_decision_wall_ms_by_decision",
        ),
        (
            {"full_decision_wall_ms_by_decision": [0.0, 500.0]},
            [_helper_record(), _helper_record()],
            1.0,
            r"full_decision_wall_ms_by_decision",
        ),
        ({"macondo_bestplay_wall_ms_total": float("inf")}, [_helper_record(), _helper_record()], 1.0, "macondo_bestplay_wall"),
        (
            {"macondo_bestplay_context_errors": ["", "deadline"]},
            [_helper_record(), _helper_record()],
            1.0,
            "context_error",
        ),
        ({}, [_helper_record()], 1.0, "call count"),
        ({}, [_helper_record(), _helper_record(timed_out=True)], 1.0, "timed_out"),
        ({}, [_helper_record(), _helper_record(user_cpu_seconds=float("nan"))], 1.0, "user_cpu"),
        ({}, [_helper_record(), _helper_record()], float("nan"), "mitsake_process_cpu"),
    ],
)
def test_attach_fails_closed_on_bad_synthetic_records(row_overrides, records, cpu, match):
    with pytest.raises(m962.M962IntegrityError, match=match):
        m962.attach_and_validate_game_telemetry(
            _game_row(**row_overrides),
            records,
            mitsake_process_cpu_seconds=cpu,
        )


def test_read_only_appended_helper_trace_bytes(tmp_path: Path):
    path = tmp_path / "helper.jsonl"
    first = _helper_record(pid=11)
    path.write_text(json.dumps(first) + "\n", encoding="utf-8")
    offset = m962.helper_trace_byte_offset(path)
    second = _helper_record(pid=12, wall_seconds=2.0)
    with path.open("ab") as handle:
        handle.write((json.dumps(second) + "\n").encode("utf-8"))
    records = m962.read_appended_helper_records(path, offset)
    assert len(records) == 1
    assert records[0]["pid"] == 12
    assert records[0]["wall_seconds"] == 2.0


def test_wrap_play_search_forces_collect_flags_and_hides_live_spread(tmp_path: Path, monkeypatch):
    trace = tmp_path / "helper.jsonl"
    monkeypatch.setenv("MITSAKE_MACONDO_HELPER_TRACE_JSONL", str(trace))
    captured_kwargs = {}

    def fake_play(*_args, **kwargs):
        captured_kwargs.update(kwargs)
        with trace.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(_helper_record()) + "\n")
            handle.write(json.dumps(_helper_record()) + "\n")
        return _game_row()

    wrapped = m962.wrap_play_search_vs_macondo(fake_play)
    row = wrapped(object(), 20299175, collect_decision_wall=False, collect_macondo_bestplay_wall=False)
    assert captured_kwargs["collect_decision_wall"] is True
    assert captured_kwargs["collect_macondo_bestplay_wall"] is True
    assert row["macondo_process_cpu_seconds"] == pytest.approx(1.0)
    assert math.isfinite(row["mitsake_process_cpu_seconds"])
    live = m962.sanitize_live_stdout_line(
        f"game 1/1 seed={row['seed']} spread={row['spread_search']} wall={row['wall_seconds']:.1f}s"
    )
    assert live == "game 1/1 seed=20299175"


def test_refuse_turn_jsonl_flag():
    with pytest.raises(m962.M962IntegrityError, match="turn-jsonl"):
        m962.refuse_turn_jsonl_if_present(["--json-out", "x.json", "--turn-jsonl-out", "turns.jsonl"])
    m962.refuse_turn_jsonl_if_present(["--json-out", "x.json", "--games", "200"])


class _FakeSpec:
    def __init__(self, origin, submodule_search_locations=None):
        self.origin = None if origin is None else str(origin)
        self.submodule_search_locations = submodule_search_locations


def _fake_interpreter_layout(tmp_path: Path) -> tuple[Path, Path, Path]:
    venv = tmp_path / "venv"
    scripts = venv / "Scripts"
    site = venv / "Lib" / "site-packages"
    pkg = site / "scrabble_native"
    pkg.mkdir(parents=True)
    scripts.mkdir(parents=True)
    interpreter = scripts / "python.exe"
    interpreter.write_bytes(b"")
    return interpreter, pkg, site


@pytest.fixture
def _unload_native_submodule(monkeypatch):
    monkeypatch.delitem(sys.modules, "scrabble_native.scrabble_native", raising=False)


def test_resolve_compiled_pyd_when_package_spec_origin_is_init_py(
    tmp_path: Path, monkeypatch, _unload_native_submodule
):
    interpreter, pkg, _site = _fake_interpreter_layout(tmp_path)
    init_py = pkg / "__init__.py"
    init_py.write_text("# package\n", encoding="utf-8")
    compiled = pkg / "scrabble_native.cp313-win_amd64.pyd"
    compiled.write_bytes(b"compiled-extension")

    def fake_find_spec(name: str):
        if name == "scrabble_native":
            return _FakeSpec(init_py, [str(pkg)])
        if name == "scrabble_native.scrabble_native":
            return None
        return None

    monkeypatch.setattr(m962.importlib.util, "find_spec", fake_find_spec)
    resolved = m962.resolve_native_extension(tmp_path / "mitsake", interpreter)
    assert resolved == compiled.resolve()
    assert resolved.suffix.lower() == ".pyd"
    assert resolved.name != "__init__.py"


def test_resolve_fails_closed_when_compiled_pyd_missing(
    tmp_path: Path, monkeypatch, _unload_native_submodule
):
    interpreter, pkg, _site = _fake_interpreter_layout(tmp_path)
    init_py = pkg / "__init__.py"
    init_py.write_text("# package\n", encoding="utf-8")

    def fake_find_spec(name: str):
        if name == "scrabble_native":
            return _FakeSpec(init_py, [str(pkg)])
        if name == "scrabble_native.scrabble_native":
            return None
        return None

    monkeypatch.setattr(m962.importlib.util, "find_spec", fake_find_spec)
    with pytest.raises(m962.M962IntegrityError, match=r"\.pyd"):
        m962.resolve_native_extension(tmp_path / "mitsake", interpreter)
