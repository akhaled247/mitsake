"""M-1001 fixture seed and validate-only tests (no execute)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1001_depth2_imm_backup_local_screen.py"


def _load():
    spec = importlib.util.spec_from_file_location("m1001", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_fixture_seeds_twelve_and_disjoint_from_prior_cohorts():
    m = _load()
    assert len(m.FIXTURE_SEEDS) == 12
    assert m.FIXTURE_SEEDS[0] == 100110007
    assert m.FIXTURE_SEEDS[-1] == 100110117
    assert not m.seed_exclusion_errors()


def test_validate_only_json_shape():
    m = _load()
    payload = m.validate_only()
    assert payload["experiment_id"] == "M-1001"
    assert payload["validate_only"] is True
    assert "integrity_ready" in payload
    text = json.dumps(payload)
    assert "100110007" in text