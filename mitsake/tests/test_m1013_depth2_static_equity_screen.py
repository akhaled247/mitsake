"""M-1013 fixture seed, court guard, activation smoke, validate-only (no execute)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1013_depth2_static_equity_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1013_depth2_static_equity_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1013", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1013_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 101310007
    assert m.FIXTURE_SEEDS[-1] == 101310117
    assert not m.seed_exclusion_errors()


def test_m1013_mechanism_activation_on_registered_fixtures(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    # Canonical public unseen ordering changes the deterministic RNG stream
    # relative to the historical pre-canonical fixture. Exercise registered
    # fixtures until the mechanism activates rather than depending on a
    # pre-canonical first-fixture coincidence.
    for fixture_seed in m.FIXTURE_SEEDS:
        game = m.fixture_game(lex, fixture_seed)
        search_seed = fixture_seed ^ m.SEARCH_RNG_XOR
        control = m.run_arm(game, search_seed=search_seed, depth2_inner_eval="score")
        treatment = m.run_arm(game, search_seed=search_seed, depth2_inner_eval="static_equity")
        assert control["depth2_inner_eval"] == "score"
        assert treatment["depth2_inner_eval"] == "static_equity"
        assert control["simulations"] == m.EXPECTED_SIMULATIONS
        assert treatment["simulations"] == m.EXPECTED_SIMULATIONS
        assert control["move_legal"] and treatment["move_legal"]
        if control["action_digest"] != treatment["action_digest"]:
            return
    pytest.fail("static_equity mechanism did not activate on any registered fixture")


def test_m1013_validate_only_integrity():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1013"
    assert payload["integrity_ready"], payload.get("errors")