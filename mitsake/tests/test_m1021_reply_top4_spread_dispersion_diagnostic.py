"""M-1021 validate-only tests (diagnostic; no execute in CI by default)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1021_reply_top4_spread_dispersion_diagnostic.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1021_reply_top4_spread_dispersion_diagnostic_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1021", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1021_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_disjoint():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 102110007
    assert not m.seed_exclusion_errors()


def test_m1021_validate_only_passes():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1021"
    assert payload["integrity_ready"], payload.get("errors")