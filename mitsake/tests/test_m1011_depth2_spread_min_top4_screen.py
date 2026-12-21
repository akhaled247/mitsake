"""M-1011 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1011_depth2_spread_min_top4_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1011_depth2_spread_min_top4_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1011", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1011_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 101110007
    assert m.FIXTURE_SEEDS[-1] == 101110117
    assert not m.seed_exclusion_errors()


def test_m1011_validate_only_passes():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1011"
    assert payload["integrity_ready"], payload.get("errors")