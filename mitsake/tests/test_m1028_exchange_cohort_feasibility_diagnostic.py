"""M-1028 feasibility: fixed seeds, validate-only, classifier smoke."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1028_exchange_cohort_feasibility_diagnostic.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1028_exchange_cohort_feasibility_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1028", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1028_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_fixed_block():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 102820007
    assert m.FIXTURE_SEEDS[-1] == 102820117
    assert m.WARMUP_PLIES == 12
    assert not m.seed_exclusion_errors()


def test_m1028_validate_only_integrity():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1028"
    assert payload["integrity_ready"], payload.get("errors")
    assert payload["prior_broad_scan"]["status"] == "INTERRUPTED_INCOMPLETE"
    assert payload["prior_broad_scan"]["rerun_forbidden"] is True


@pytest.mark.skipif(
    not (ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native").is_dir(),
    reason="native extension not built",
)
def test_m1028_warmup_snapshot_smoke(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    m = _load()
    classify = m._load_m1027_classifier()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    row = m.warmup_snapshot(lex, m.FIXTURE_SEEDS[0], classify=classify)
    assert row["bag_count"] >= 0
    assert row["last_opponent_transition"]["kind"] in {
        "play",
        "exchange",
        "pass",
        "unknown",
    }