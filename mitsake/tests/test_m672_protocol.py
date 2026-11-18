from __future__ import annotations

import subprocess

from scripts.m672_run import ROOT, panel_command


def test_m672_panel_commands_are_accepted_by_frozen_panel_cli() -> None:
    for stage in ("screen", "confirm"):
        for arm in ("control", "treatment"):
            command = panel_command(stage, arm)
            assert "--search-engine" not in command
            result = subprocess.run(
                command + ["--help"], cwd=ROOT, capture_output=True, text=True, check=False
            )
            assert result.returncode == 0, result.stderr
            assert "unrecognized arguments" not in result.stderr


def test_backend_is_selected_through_environment() -> None:
    source = (ROOT / "scrabble_engine" / "agents.py").read_text(encoding="utf-8")
    assert 'os.environ.get("SCRABBLE_ENGINE", "rust")' in source
