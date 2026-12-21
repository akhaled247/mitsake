"""M-1015 guards: synthetic states only for unit tests; evaluation seeds via runners."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1015_depth2_stage_hotspot_performance_preregistration.md"
)
PROFILE_SCRIPT = SCRIPTS / "m1015_depth2_stage_profile.py"
SCREEN_SCRIPT = SCRIPTS / "m1015_depth2_performance_screen.py"


@pytest.fixture(scope="module")
def venv_python() -> Path:
    return ROOT / ".venv" / "Scripts" / "python.exe"


def test_prereg_exists():
    assert PREREG.is_file()


def test_profile_validate_only(venv_python: Path):
    if not venv_python.is_file():
        pytest.skip("venv missing")
    out = subprocess.check_output(
        [str(venv_python), str(PROFILE_SCRIPT), "--validate-only"],
        cwd=str(ROOT),
        text=True,
    )
    payload = json.loads(out)
    assert payload["experiment_id"] == "M-1015"
    assert payload["phase"] == "profile_selection"


def test_screen_validate_only(venv_python: Path):
    if not venv_python.is_file():
        pytest.skip("venv missing")
    proc = subprocess.run(
        [str(venv_python), str(SCREEN_SCRIPT), "--validate-only"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    profile_json = (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-1015_profile.json"
    )
    if profile_json.is_file():
        assert payload["integrity_ready"] is True
    else:
        assert payload["integrity_ready"] is False

