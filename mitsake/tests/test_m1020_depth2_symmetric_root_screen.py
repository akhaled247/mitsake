"""M-1020 guards: prereg, runner validate-only, opening fixtures, court wiring."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1020_depth2_symmetric_root_12x64_1200ms_local_screen_preregistration.md"
)
SCREEN_SCRIPT = SCRIPTS / "m1020_depth2_symmetric_root_12x64_local_screen.py"


def _load():
    spec = importlib.util.spec_from_file_location("m1020", SCREEN_SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def venv_python() -> Path:
    return ROOT / ".venv" / "Scripts" / "python.exe"


def test_prereg_exists():
    assert PREREG.is_file()
    text = PREREG.read_text(encoding="utf-8")
    assert "zero plies" in text.lower() or "zero ply" in text.lower()
    assert "symmetric_board=true` on **12 / 12**" in text or "12 / 12** positions" in text


def test_fixture_seeds_twelve_and_disjoint():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 102010007
    assert m.FIXTURE_SEEDS[-1] == 102010117
    assert m.GREEDY_PLIES == 0
    assert not m.seed_exclusion_errors()


def test_m1020_fixtures_are_zero_ply_empty_openings():
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    if not m.LEXICON_PATH.is_file():
        pytest.skip("nwl23 lexicon missing")
    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    for seed in m.FIXTURE_SEEDS:
        game = m.fixture_game(lex, seed)
        assert m.is_empty_opening(game), seed


def test_screen_validate_only(venv_python: Path):
    if not venv_python.is_file():
        pytest.skip("venv missing")
    proc = subprocess.run(
        [str(venv_python), str(SCREEN_SCRIPT), "--validate-only"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["experiment_id"] == "M-1020"
    json_out = (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-1020_profile.json"
    )
    if json_out.is_file():
        assert payload["integrity_ready"] is False
    else:
        assert payload["integrity_ready"] is True


@pytest.mark.skip(reason="M-1020 12x64@1200 eligibility reverted after GATES_FAILED closeout")
def test_m1020_court_accepts_symmetric_flag():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.agents import SearchAgent

    agent = SearchAgent(
        seed=1,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        search_depth2_symmetric_root_support=True,
    )
    assert agent.search_depth2_symmetric_root_support is True


def test_m1020_court_rejects_pair_trial_with_symmetric():
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="M952"):
        SearchAgent(
            seed=1,
            candidates=12,
            trials=64,
            rollout_depth=2,
            rollout_depth_ms_cap=1200.0,
            candidate_pool="equity_score_union",
            pair_trial_samples=True,
            search_depth2_symmetric_root_support=True,
        )


@pytest.mark.skip(reason="M-1020 symmetric telemetry exports reverted after GATES_FAILED closeout")
def test_symmetric_telemetry_exported():
    scrabble_native = pytest.importorskip("scrabble_native")
    assert callable(scrabble_native.last_symmetric_root_support_board)
    assert callable(scrabble_native.last_symmetric_root_support_orbits_removed)


@pytest.mark.skip(reason="M-1020 eligibility reverted after GATES_FAILED closeout")
@pytest.mark.skipif(
    not (ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native").is_dir(),
    reason="native extension not built",
)
def test_m1020_symmetric_activation_on_first_opening_fixture(monkeypatch):
    """One paired control/treatment choose: symmetry flag and orbit removal on empty board."""
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    monkeypatch.setenv("MITSAKE_SEARCH_PARALLEL_WORKERS", "1")
    m = _load()
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(m.LEXICON_PATH.resolve()))
    game = m.fixture_game(lex, m.FIXTURE_SEEDS[0])
    assert m.is_empty_opening(game)
    search_seed = m.FIXTURE_SEEDS[0] ^ m.SEARCH_RNG_XOR
    control = m.run_arm(game, search_seed=search_seed, symmetric=False)
    treatment = m.run_arm(game, search_seed=search_seed, symmetric=True)
    assert control["move_legal"] and treatment["move_legal"]
    assert treatment["symmetric_board"] is True
    assert treatment["orbits_removed"] > 0