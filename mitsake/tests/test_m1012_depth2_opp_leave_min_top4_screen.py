"""M-1012 fixture seed, court guard, validate-only, and per-call activation delta tests."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1012_depth2_opp_leave_min_top4_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1012_depth2_opp_leave_min_top4_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1012", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1012_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 101210007
    assert m.FIXTURE_SEEDS[-1] == 101210117
    assert not m.seed_exclusion_errors()


def test_m1012_profile_artifacts_exist():
    profile = (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-1012_profile.json"
    )
    assert profile.is_file()
    data = json.loads(profile.read_text(encoding="utf-8"))
    assert data["experiment_id"] == "M-1012"
    assert data["status"] == "GATES_FAILED"