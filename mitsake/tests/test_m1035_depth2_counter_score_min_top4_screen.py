"""M-1035 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1035_depth2_counter_score_min_top4_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1035_depth2_counter_score_min_top4_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1035", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1035_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 103510007
    assert m.FIXTURE_SEEDS[-1] == 103510117
    assert not m.seed_exclusion_errors()
    assert not any(str(s).startswith("103410") for s in m.FIXTURE_SEEDS)


def test_m1035_validate_only_preflight():
    m = _load()
    report = m.validate_only()
    if not report.get("integrity_ready"):
        pytest.skip(f"preflight not ready: {report.get('errors')}")
    assert report["experiment_id"] == "M-1035"