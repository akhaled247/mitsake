"""M-1006 fixture seed, court guard, and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1006_depth2_score_exch_local_screen.py"
PREREG = (
    ROOT.parent
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-1006_depth2_score_exch_local_screen_preregistration.md"
)


def _load():
    spec = importlib.util.spec_from_file_location("m1006", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_m1006_preregistration_present():
    assert PREREG.is_file()


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 100610007
    assert m.FIXTURE_SEEDS[-1] == 100610117
    assert not m.seed_exclusion_errors()


def test_validate_only_json_shape():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1006"
    assert payload["validate_only"] is True
    assert "integrity_ready" in payload
    text = json.dumps(payload)
    assert "100610007" in text


def test_m1006_score_exch_court_constructible():
    from scrabble_engine.agents import SearchAgent

    SearchAgent(
        seed=1006,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=3_600_000.0,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        depth2_inner_eval="score_exch",
        depth2_transition="legacy",
        search_depth2_allocator="uniform",
    )

