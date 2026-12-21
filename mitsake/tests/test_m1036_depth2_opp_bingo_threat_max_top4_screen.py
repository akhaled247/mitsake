"""M-1036 fixture seed, court guard, validate-only, and native API tests (no execute)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1036_depth2_opp_bingo_threat_max_top4_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1036_depth2_opp_bingo_threat_max_top4_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1036", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1036_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 103610007
    assert m.FIXTURE_SEEDS[-1] == 103610117
    assert not m.seed_exclusion_errors()


def test_m1036_validate_only_integrity():
    m = _load()
    result = m.validate_only()
    assert result["experiment_id"] == "M-1036"
    assert result["fixture_seeds"] == list(m.FIXTURE_SEEDS)
    assert result["integrity_ready"] is False
    assert any("permanently retired" in error for error in result["errors"])


def test_m1036_execute_is_hard_disabled():
    m = _load()
    with pytest.raises(SystemExit, match="permanently retired"):
        m.execute()


def test_search_agent_rejects_retired_treatment():
    from scrabble_engine.agents import SearchAgent

    m = _load()
    with pytest.raises(ValueError, match="opp_bingo_threat_max_top4"):
        SearchAgent(
            seed=1,
            depth2_inner_eval="opp_bingo_threat_max_top4",
            **{k: v for k, v in m._court_kwargs(depth2_inner_eval="score").items() if k != "depth2_inner_eval"},
        )


def test_native_activation_counter_was_removed():
    import scrabble_native

    assert not hasattr(scrabble_native, "last_opp_bingo_threat_max_top4_activation_count")
