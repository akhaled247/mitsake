"""M-1016 guards: prereg, runner validate-only, and native parity."""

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
    / "M-1016_depth2_parallel_inner_movegen_local_screen_preregistration.md"
)
SCREEN_SCRIPT = SCRIPTS / "m1016_depth2_parallel_inner_movegen_screen.py"


@pytest.fixture(scope="module")
def venv_python() -> Path:
    return ROOT / ".venv" / "Scripts" / "python.exe"


def test_prereg_exists():
    assert PREREG.is_file()


def test_screen_validate_only(venv_python: Path):
    if not venv_python.is_file():
        pytest.skip("venv missing")
    proc = subprocess.run(
        [str(venv_python), str(SCREEN_SCRIPT), "--validate-only"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["experiment_id"] == "M-1016"
    if (ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-1016_performance.json").is_file():
        assert payload["integrity_ready"] is False
    else:
        assert payload["integrity_ready"] is True


def test_m1016_agent_kwarg_rejects_wrong_court():
    scrabble_native = pytest.importorskip("scrabble_native")
    _ = scrabble_native
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="M-1016"):
        SearchAgent(
            seed=1,
            candidates=12,
            trials=8,
            rollout_depth=2,
            search_depth2_parallel_inner_movegen=True,
        )


def test_parallel_inner_movegen_rust_unit(venv_python: Path):
    if not venv_python.is_file():
        pytest.skip("venv missing")
    cargo = subprocess.run(
        [
            "cargo",
            "test",
            "--manifest-path",
            str(ROOT / "scrabble_native" / "Cargo.toml"),
            "parallel_inner_best_matches_serial_best_play",
            "--lib",
            "--",
            "--nocapture",
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert cargo.returncode == 0, cargo.stderr[-2000:]