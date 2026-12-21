"""M-1023 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1023_depth2_equity_charge_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1023_depth2_equity_charge_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1023", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1023_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 102310007
    assert m.FIXTURE_SEEDS[-1] == 102310117
    assert not m.seed_exclusion_errors()


def test_m1023_validate_only_integrity():
    m = _load()
    result = m.validate_only()
    assert result["experiment_id"] == "M-1023"
    assert result["fixture_seeds"] == list(m.FIXTURE_SEEDS)