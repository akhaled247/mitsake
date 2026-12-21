"""M-1005 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1005_native_partial_crn_rack_pairs_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1005_native_partial_crn_rack_pairs_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1005", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1005_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 100510007
    assert m.FIXTURE_SEEDS[-1] == 100510117
    assert not m.seed_exclusion_errors()


def test_validate_only_json_shape():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1005"
    assert payload["validate_only"] is True
    assert "integrity_ready" in payload
    text = json.dumps(payload)
    assert "100510007" in text


def test_m1005_treatment_court_constructible():
    from scrabble_engine.agents import SearchAgent

    SearchAgent(
        seed=1005,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=3_600_000.0,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        depth2_inner_eval="score",
        depth2_transition="legacy",
        search_depth2_allocator="uniform",
        pair_trial_samples=True,
        search_native_partial_opponent_rack=True,
    )


def test_native_partial_requires_pair_trial_and_court():
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="search_native_partial_opponent_rack"):
        SearchAgent(
            seed=1005,
            candidates=12,
            trials=64,
            rollout_depth=2,
            rollout_depth_ms_cap=3_600_000.0,
            candidate_pool="equity_score_union",
            search_native_partial_opponent_rack=True,
            pair_trial_samples=False,
        )


def test_m1005_profile_integrity():
    profile = (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-1005_profile.json"
    )
    if not profile.is_file():
        pytest.skip("profile not written yet")
    data = json.loads(profile.read_text(encoding="utf-8"))
    assert data.get("experiment_id") == "M-1005"
    assert data.get("court", {}).get("trials") == 64