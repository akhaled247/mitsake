"""Synthetic schema tests for M-995 M-966 costly-position diagnostic (no vault I/O)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m995_m966_costly_position_diagnostic.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("m995_diag", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_synthetic_turn_log_ranking_and_swings():
    m995 = _load_module()
    panel = m995.build_synthetic_panel()
    report = m995.analyze_panel(
        panel,
        results_path=Path("test://synthetic"),
        results_sha256="0" * 64,
        repo_root=ROOT.parent,
        top_games=2,
        top_swings=10,
        gcg_root=None,
    )
    assert report["status"] == m995.STATUS
    losses = report["highest_loss_games"]
    assert losses[0]["seed"] == 900001
    assert losses[0]["final_spread_search"] == -8
    swings = report["largest_negative_margin_swings"]
    assert any(row["margin_swing_search_minus_macondo"] == -15 for row in swings)
    worst = next(row for row in swings if row["margin_swing_search_minus_macondo"] == -15)
    assert worst["turn_index"] == 1
    pos = worst["position"]
    assert pos["board"] is not None
    assert "limitations" in pos


def test_expected_results_pin_constant():
    m995 = _load_module()
    assert len(m995.EXPECTED_RESULTS_SHA256) == 64
    assert m995.BASE_SEED == 20299575