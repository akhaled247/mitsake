"""M-1033 fixture seeds, validate-only, phase-stream reply mechanism smoke (no execute)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1033_depth2_phase_stream_reply_late_game_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1033_depth2_phase_stream_reply_late_game_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1033", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1033_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 103310007
    assert m.FIXTURE_SEEDS[-1] == 103310117
    assert not m.seed_exclusion_errors()


@pytest.mark.skipif(
    not (ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native").is_dir(),
    reason="native extension not built",
)
def test_m1033_phase_stream_reply_changes_candidate_means_on_first_fixture(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    game = m.fixture_game(lex, m.FIXTURE_SEEDS[0])
    unseen = m.tiles_unseen(game.public_view())
    assert m.MIN_TILES_UNSEEN <= unseen <= m.MAX_TILES_UNSEEN
    search_seed = m.FIXTURE_SEEDS[0] ^ m.SEARCH_RNG_XOR
    control = m.run_arm(game, search_seed=search_seed, reply_eval="max_score")
    treatment = m.run_arm(
        game, search_seed=search_seed, reply_eval="equity_softmax_phase_stream"
    )
    assert control["reply_eval"] == "max_score"
    assert treatment["reply_eval"] == "equity_softmax_phase_stream"
    assert control["simulations"] == m.EXPECTED_SIMULATIONS
    assert treatment["simulations"] == m.EXPECTED_SIMULATIONS
    assert control["move_legal"] and treatment["move_legal"]
    assert m.reply_policy_mechanism_active(control, treatment)


def test_m1033_validate_only_integrity():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1033"
    assert payload["integrity_ready"], payload.get("errors")
    assert len(payload.get("fixture_checks") or []) == 12