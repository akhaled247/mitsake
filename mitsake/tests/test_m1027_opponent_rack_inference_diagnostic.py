"""M-1027 diagnostic: seeds, validate-only, transition classifier smoke."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1027_opponent_rack_inference_diagnostic.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1027_opponent_rack_inference_diagnostic_preregistration.md"
)
ANALYSIS = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1027_source_selection_analysis.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1027", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1027_preregistration_and_analysis_present():
    assert PREREG.is_file()
    assert ANALYSIS.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 102710007
    assert m.FIXTURE_SEEDS[-1] == 102710117
    assert not m.seed_exclusion_errors()


def test_m1027_validate_only_integrity():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1027"
    assert payload["integrity_ready"], payload.get("errors")


@pytest.mark.skipif(
    not (ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native").is_dir(),
    reason="native extension not built",
)
def test_classify_opponent_play_transition_on_fixture(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    own_view, own_move, current = m.belief_context(lex, m.FIXTURE_SEEDS[0])
    cls = m.classify_opponent_transition(own_view, own_move, current)
    assert cls["kind"] in {"play", "exchange", "pass", "unknown"}