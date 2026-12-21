"""M-1018 fixture seed, court guard, activation smoke, validate-only (no execute)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1018_depth2_static_equity_reply_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1018_depth2_static_equity_reply_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1018", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1018_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 101810007
    assert m.FIXTURE_SEEDS[-1] == 101810117
    assert not m.seed_exclusion_errors()


@pytest.mark.skip(reason="M-1018 mechanism reverted after GATES_FAILED closeout")
@pytest.mark.skipif(
    not (ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native").is_dir(),
    reason="native extension not built",
)
def test_m1018_mechanism_activation_on_first_fixture(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    game = m.fixture_game(lex, m.FIXTURE_SEEDS[0])
    search_seed = m.FIXTURE_SEEDS[0] ^ m.SEARCH_RNG_XOR
    control = m.run_arm(game, search_seed=search_seed, depth2_inner_eval="score")
    treatment = m.run_arm(game, search_seed=search_seed, depth2_inner_eval="static_equity_reply")
    assert control["depth2_inner_eval"] == "score"
    assert treatment["depth2_inner_eval"] == "static_equity_reply"
    assert control["simulations"] == m.EXPECTED_SIMULATIONS
    assert treatment["simulations"] == m.EXPECTED_SIMULATIONS
    assert control["move_legal"] and treatment["move_legal"]
    assert control["depth2_cap_hit"] is False and treatment["depth2_cap_hit"] is False


def test_m1018_validate_only_integrity():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1018"
    assert payload["integrity_ready"], payload.get("errors")