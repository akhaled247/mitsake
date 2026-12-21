"""M-1031 runner preflight."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_m1031_validate_only_passes():
    script = (
        Path(__file__).resolve().parents[1]
        / "scripts"
        / "m1031_depth2_near_score_fixed12_cardinality_local_screen.py"
    )
    proc = subprocess.run(
        [sys.executable, str(script), "--validate-only"],
        cwd=str(script.parents[1]),
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert '"integrity_ready": true' in proc.stdout