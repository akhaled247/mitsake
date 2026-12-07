"""Asset-free opt-in Macondo BestPlay METRICS_JSON wall (no NWL23, no seeds)."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_client import (
    MacondoBestPlayTelemetryError,
    macondo_bot_play,
)
from scrabble_engine.macondo_match import play_search_vs_macondo
from scrabble_engine.moves import pass_move

TOY = Lexicon(["AT", "TA"])
BESTPLAY_KEYS = (
    "macondo_bestplay_wall_ms_by_decision",
    "macondo_bestplay_wall_ms_total",
    "macondo_bestplay_context_errors",
)
WALL_KEYS = (
    "mitsake_end_to_end_decision_wall_ms_by_decision",
    "mitsake_end_to_end_decision_wall_ms_total",
    "macondo_end_to_end_decision_wall_ms_by_decision",
    "macondo_end_to_end_decision_wall_ms_total",
)


class _PassAgent:
    def choose(self, _view):
        return pass_move()


def _proc(*, stdout: str, stderr: str = "", returncode: int = 0) -> MagicMock:
    proc = MagicMock()
    proc.returncode = returncode
    proc.stdout = stdout
    proc.stderr = stderr
    return proc


def _metrics_line(ns: object, context_error: object = "") -> str:
    return "METRICS_JSON:" + json.dumps(
        {"bestplay_elapsed_ns": ns, "context_error": context_error}
    )


def _call_bot(tmp_path: Path, *, stdout: str, stderr: str = "", returncode: int = 0, **kwargs):
    fake_exe = tmp_path / "macondo-cgp-bot.exe"
    fake_exe.write_text("", encoding="utf-8")
    data_dir = tmp_path / "macondo"
    data_dir.mkdir(exist_ok=True)
    with patch(
        "scrabble_engine.macondo_client.subprocess.run",
        return_value=_proc(stdout=stdout, stderr=stderr, returncode=returncode),
    ):
        plays = macondo_bot_play(
            "synthetic cgp",
            bot_code="NO_LEAVE_BOT",
            cgp_bot_exe=fake_exe,
            macondo_data_dir=data_dir,
            **kwargs,
        )
    return plays


def test_macondo_bot_play_requests_metrics_json_env_only_with_callback(
    tmp_path: Path, monkeypatch
):
    monkeypatch.setenv("MACONDO_BOT_BESTPLAY_METRICS_JSON", "inherited")
    captured: dict = {}

    def fake_run(_cmd, **kwargs):
        captured["env"] = kwargs["env"]
        return _proc(stdout=_metrics_line(4) + "\nPLAY: PASS\n")

    fake_exe = tmp_path / "macondo-cgp-bot.exe"
    fake_exe.write_text("", encoding="utf-8")
    data_dir = tmp_path / "macondo"
    data_dir.mkdir(exist_ok=True)
    with patch("scrabble_engine.macondo_client.subprocess.run", side_effect=fake_run):
        plays = macondo_bot_play(
            "synthetic cgp",
            bot_code="NO_LEAVE_BOT",
            cgp_bot_exe=fake_exe,
            macondo_data_dir=data_dir,
        )
        assert plays == ["PASS"]
        assert "MACONDO_BOT_BESTPLAY_METRICS_JSON" not in captured["env"]
        plays = macondo_bot_play(
            "synthetic cgp",
            bot_code="NO_LEAVE_BOT",
            cgp_bot_exe=fake_exe,
            macondo_data_dir=data_dir,
            on_bestplay_metrics=lambda _m: None,
        )
        assert plays == ["PASS"]
        assert captured["env"]["MACONDO_BOT_BESTPLAY_METRICS_JSON"] == "1"


def test_macondo_bot_play_default_ignores_metrics_and_returns_plays(tmp_path: Path):
    stdout = _metrics_line(True) + "\nMETRICS_JSON:{bad}\nPLAY: PASS\n"
    plays = _call_bot(tmp_path, stdout=stdout)
    assert plays == ["PASS"]


def test_macondo_bot_play_callback_parses_one_record(tmp_path: Path):
    stdout = _metrics_line(1_500_000, "deadline") + "\nPLAY: PASS\n"
    captured: list = []
    plays = _call_bot(tmp_path, stdout=stdout, on_bestplay_metrics=captured.append)
    assert plays == ["PASS"]
    assert captured == [
        {"bestplay_elapsed_ns": 1_500_000, "context_error": "deadline"}
    ]


def test_macondo_bot_play_rejects_bool_duplicate_missing_malformed(tmp_path: Path):
    cases = [
        _metrics_line(True) + "\nPLAY: PASS\n",
        _metrics_line(1) + "\n" + _metrics_line(2) + "\nPLAY: PASS\n",
        "PLAY: PASS\n",
        "METRICS_JSON:{not-json}\nPLAY: PASS\n",
        "METRICS_JSON:" + json.dumps({"bestplay_elapsed_ns": 1}) + "\nPLAY: PASS\n",
        "METRICS_JSON:" + json.dumps({"bestplay_elapsed_ns": -1, "context_error": ""})
        + "\nPLAY: PASS\n",
    ]
    for stdout in cases:
        with pytest.raises(MacondoBestPlayTelemetryError):
            _call_bot(tmp_path, stdout=stdout, on_bestplay_metrics=lambda _m: None)


def test_macondo_bot_play_checks_subprocess_success_before_telemetry(tmp_path: Path):
    called = []
    stdout = _metrics_line(3) + "\nPLAY: PASS\n"
    with pytest.raises(RuntimeError, match="exited with code 7"):
        _call_bot(
            tmp_path,
            stdout=stdout,
            returncode=7,
            on_bestplay_metrics=called.append,
        )
    assert called == []


def test_bestplay_wall_absent_by_default_and_lua_rejected_before_game(monkeypatch):
    common = dict(
        game_index=0,
        macondo_exe=Path("/unused/macondo"),
        macondo_cwd=Path("/unused"),
        lua_script=None,
        max_turns=4,
        search_candidates=1,
        search_trials=1,
        search_exact_endgame_tile_threshold=0,
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match._search_agent",
        lambda *_a, **_k: _PassAgent(),
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match._MacondoAgent",
        lambda *_a, **_k: _PassAgent(),
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match.search_agent_game_diagnostics",
        lambda _agent: {},
    )
    default_row = play_search_vs_macondo(TOY, 1, **common)
    assert all(key not in default_row for key in BESTPLAY_KEYS)
    assert all(key not in default_row for key in WALL_KEYS)

    created = []

    def boom(*_a, **_k):
        created.append(True)
        raise AssertionError("Game.new must not run for unsupported oracle")

    monkeypatch.setattr("scrabble_engine.macondo_match.Game.new", boom)
    with pytest.raises(ValueError, match="CGP bot helper"):
        play_search_vs_macondo(TOY, 1, collect_macondo_bestplay_wall=True, **common)
    assert created == []


def test_toy_match_bestplay_order_sum_and_context_errors(monkeypatch, tmp_path: Path):
    fake_exe = tmp_path / "macondo-cgp-bot.exe"
    fake_exe.write_text("", encoding="utf-8")
    records = [
        (_metrics_line(1_000_000, "") + "\nPLAY: PASS\n"),
        (_metrics_line(2_500_000, "context deadline exceeded") + "\nPLAY: PASS\n"),
    ]

    def fake_run(_cmd, **_kwargs):
        return _proc(stdout=records.pop(0))

    monkeypatch.setattr("scrabble_engine.macondo_client.subprocess.run", fake_run)
    monkeypatch.setattr(
        "scrabble_engine.macondo_match._search_agent",
        lambda *_a, **_k: _PassAgent(),
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match.search_agent_game_diagnostics",
        lambda _agent: {},
    )
    events = []
    row = play_search_vs_macondo(
        TOY,
        1,
        game_index=0,
        macondo_exe=Path("/unused/macondo"),
        macondo_cwd=tmp_path,
        lua_script=None,
        opponent_id="macondo-no-leave",
        cgp_bot_exe=fake_exe,
        max_turns=4,
        search_candidates=1,
        search_trials=1,
        search_exact_endgame_tile_threshold=0,
        collect_macondo_bestplay_wall=True,
        collect_decision_wall=True,
        turn_observer=events.append,
    )
    assert [event["player"] for event in events] == [0, 1, 0, 1]
    assert row["macondo_bestplay_wall_ms_by_decision"] == [1.0, 2.5]
    assert row["macondo_bestplay_wall_ms_total"] == 3.5
    assert row["macondo_bestplay_context_errors"] == ["", "context deadline exceeded"]
    assert row["macondo_bestplay_wall_ms_total"] == sum(
        row["macondo_bestplay_wall_ms_by_decision"]
    )
    assert "mitsake_end_to_end_decision_wall_ms_total" in row
    assert "macondo_end_to_end_decision_wall_ms_total" in row
    assert len(row["macondo_end_to_end_decision_wall_ms_by_decision"]) == 2
