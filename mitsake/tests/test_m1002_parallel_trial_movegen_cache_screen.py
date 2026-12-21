"""M-1002 artifacts and preflight (production wiring reverted after screen)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
SCRIPT = PACKAGE / "scripts" / "m1002_parallel_trial_movegen_cache_screen.py"
PREREG = (
    REPO
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1002_parallel_trial_movegen_context_cache_preregistration.md"
)
PROFILE = (
    REPO
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1002_profile.json"
)


def test_m1002_prereg_exists():
    assert PREREG.is_file()


def test_m1002_validate_only():
    out = subprocess.check_output(
        [sys.executable, str(SCRIPT), "--validate-only"],
        cwd=str(PACKAGE),
        text=True,
    )
    data = json.loads(out)
    assert data["experiment_id"] == "M-1002"
    assert data.get("integrity_ready") is True, data.get("errors")


def test_m1002_profile_recorded_parity_and_speed_gates():
    assert PROFILE.is_file(), "execute screen to produce M-1002_profile.json"
    data = json.loads(PROFILE.read_text(encoding="utf-8"))
    gates = data["gates"]
    assert gates["parity_all_pairs"] is True
    assert data["parity_pairs"] == 96
    assert gates["median_of_medians_at_most_0p95"] is False