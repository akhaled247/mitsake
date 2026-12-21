from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m1122_leaf_model.py"


def _load_model_module():
    spec = importlib.util.spec_from_file_location("m1122_leaf_model", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_postrefill_rack_features_use_full_actor_rack():
    module = _load_model_module()
    row = {
        "board": "." * 225,
        "rack": ["A", "?"],
        "actor": 0,
        "scores": [10, 5],
        "bag": 80,
        "ply": 12,
        "kind": "play",
    }
    x = module.features(row)
    assert x.shape == (1301,)
    assert np.isclose(x[1260], 1 / 7)
    assert np.isclose(x[1286], 1 / 7)
    assert np.isclose(x[1287], 2 / 7)


def test_feature_schema_rejects_racks_larger_than_seven():
    module = _load_model_module()
    row = {
        "board": "." * 225,
        "rack": ["A"] * 8,
        "actor": 0,
        "scores": [0, 0],
        "bag": 80,
    }
    try:
        module.features(row)
    except ValueError as exc:
        assert "exceeds seven" in str(exc)
    else:
        raise AssertionError("invalid rack size was accepted")
