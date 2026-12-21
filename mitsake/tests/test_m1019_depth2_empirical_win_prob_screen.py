"""M-1019 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1019_depth2_empirical_win_prob_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1019_depth2_empirical_win_prob_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1019", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1019_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 101910007
    assert m.FIXTURE_SEEDS[-1] == 101910117
    assert not m.seed_exclusion_errors()


def test_m1019_validate_only_integrity_ready():
    m = _load()
    report = m.validate_only()
    assert report["experiment_id"] == "M-1019"
    assert report["integrity_ready"] is True
    assert not report["errors"]


def test_m1019_court_objectives_distinct():
    m = _load()
    control = m._court_kwargs(depth2_objective="spread")
    treatment = m._court_kwargs(depth2_objective="empirical_win_prob")
    assert control["depth2_objective"] == "spread"
    assert treatment["depth2_objective"] == "empirical_win_prob"
    assert control["trials"] == 64
    assert control["depth2_inner_eval"] == "score"