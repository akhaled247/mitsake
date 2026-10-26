"""R1-1: Rust crate layout and workspace smoke."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CRATE = ROOT / "scrabble_native"


def test_scrabble_native_importable():
    import scrabble_native  # noqa: F401


@pytest.mark.skipif(shutil.which("cargo") is None, reason="cargo not on PATH")
def test_cargo_test_workspace_smoke():
    result = subprocess.run(
        ["cargo", "test", "workspace_smoke", "--quiet"],
        cwd=CRATE,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
