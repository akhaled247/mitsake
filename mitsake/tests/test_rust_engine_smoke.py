"""R1-1: Rust crate layout and workspace smoke."""

import shutil
import subprocess
import sys
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CRATE = ROOT / "scrabble_native"


def test_scrabble_native_importable():
    import scrabble_native  # noqa: F401


@pytest.mark.skipif(shutil.which("cargo") is None, reason="cargo not on PATH")
def test_cargo_test_workspace_smoke():
    env = os.environ.copy()
    if sys.platform == "win32":
        # Windows Store Python keeps python313.dll beside the base interpreter,
        # which Cargo's test executable does not find unless it is on PATH.
        env["PATH"] = str(Path(sys.base_prefix)) + os.pathsep + env.get("PATH", "")
    result = subprocess.run(
        ["cargo", "test", "workspace_smoke", "--quiet"],
        cwd=CRATE,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
