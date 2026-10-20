"""S4 Macondo opponent registry and ladder gates."""

import json
import subprocess
import sys
from pathlib import Path

from scrabble_engine.macondo_opponents import (
    CGP_BOT_ORACLE,
    DEFAULT_MACONDO_OPPONENT,
    LADDER_ORDER,
    effective_cgp_bot_code,
    get_macondo_opponent,
    resolve_lua_script,
)
from scrabble_engine.s4_ladder_gates import classify_prefix_panel

ROOT = Path(__file__).resolve().parents[1]
MACONDO = ROOT.parent / ".tools" / "macondo-v0.13.8"


def test_effective_cgp_bot_code_endgame_fallback():
    assert effective_cgp_bot_code("SIMMING_BOT", tiles_in_bag=10) == "SIMMING_BOT"
    assert (
        effective_cgp_bot_code("SIMMING_BOT", tiles_in_bag=0, cgp_lexicon="ENABLE1")
        == "SIMMING_BOT_NO_EG"
    )
    assert (
        effective_cgp_bot_code("LEVEL5_PROBABILISTIC", tiles_in_bag=0, cgp_lexicon="ENABLE1")
        == "LEVEL5_PROBABILISTIC"
    )
    assert (
        effective_cgp_bot_code("SIMMING_BOT", tiles_in_bag=0, cgp_lexicon="NWL23")
        == "SIMMING_BOT"
    )
    # Macondo endgame solver requires plies >= 2; shallow endgame → NO_EG static best.
    assert (
        effective_cgp_bot_code(
            "SIMMING_BOT",
            tiles_in_bag=0,
            cgp_lexicon="NWL23",
            on_turn_rack_size=1,
            opponent_rack_size=1,
        )
        == "SIMMING_BOT_NO_EG"
    )


def test_default_opponent_is_hasty():
    assert DEFAULT_MACONDO_OPPONENT == "macondo-hasty"
    spec = get_macondo_opponent("macondo-hasty")
    assert spec.bot_code == "HASTY_BOT"
    assert spec.cgp_feasible


def test_ladder_order_starts_with_hasty():
    assert LADDER_ORDER[0] == "macondo-hasty"
    assert "macondo-no-leave" in LADDER_ORDER


def test_nwl23_formal_hasty_cgp_uses_bestplay_oracle():
    spec = get_macondo_opponent("macondo-hasty-cgp")
    assert spec.bot_code == "HASTY_BOT"
    assert spec.oracle == CGP_BOT_ORACLE
    assert spec.cgp_feasible


def test_resolve_lua_prefers_repo_overlay():
    path = resolve_lua_script("macondo-hasty", MACONDO)
    assert path.name == "cgp_hasty_move.lua"
    assert "macondo_lua" in path.parts


def test_classify_significant_win():
    report = {
        "mean_spread": 10.0,
        "wins": 8,
        "draws": 0,
        "losses": 2,
        "games_detail": [{"spread_search": 10.0} for _ in range(10)],
    }
    assert classify_prefix_panel(report) == "significant_win"


def test_ex043_cli_unknown_opponent(tmp_path):
    json_out = tmp_path / "panel.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "ex043_macondo_panel.py"),
            "--base-seed",
            "20261941",
            "--games",
            "1",
            "--macondo-opponent",
            "macondo-not-a-bot",
            "--json-out",
            str(json_out),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "unknown macondo opponent" in proc.stderr.lower() or "unknown" in proc.stderr.lower()


def test_ex043_help_lists_macondo_opponent():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"), "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    assert "--macondo-opponent" in proc.stdout
