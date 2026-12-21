"""M-1032 diagnostic runner preflight."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
SCRIPT = PACKAGE / "scripts" / "m1032_root_trial_uncertainty_diagnostic.py"


def test_m1032_validate_only_passes() -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--validate-only"],
        cwd=str(PACKAGE),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr