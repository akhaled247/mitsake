"""CGP bot helper client and opponent dispatch."""

import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import (
    derive_macondo_bot_seed,
    macondo_hasty_play,
    macondo_bot_play,
    normalize_bot_short_description,
)
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.macondo_opponents import (
    CGP_BOT_ORACLE,
    LADDER_ORDER,
    MACONDO_BOT_INVENTORY,
    cgp_bot_helper_path,
    get_macondo_opponent,
    iter_cgp_bot_opponents,
    require_cgp_bot_helper,
)

ROOT = Path(__file__).resolve().parents[1]


def test_parse_macondo_play_line_score_is_int():
    lex = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lex, seed=1)
    move = parse_macondo_play_line(game.board, "8G GRAZED", lex)
    assert isinstance(move.score, int)


def test_normalize_bot_short_description():
    assert normalize_bot_short_description("(Pass)") == "PASS"
    assert normalize_bot_short_description("(exch ABC)") == "EXCH ABC"
    assert normalize_bot_short_description("8D HALER") == "8D HALER"


def test_macondo_bot_play_parses_play_line(tmp_path: Path):
    fake_exe = tmp_path / "macondo-cgp-bot.exe"
    fake_exe.write_text("", encoding="utf-8")
    data_dir = tmp_path / "macondo"
    data_dir.mkdir()

    def fake_run(cmd, **kwargs):
        assert kwargs["env"]["MACONDO_BOT_CODE"] == "NO_LEAVE_BOT"
        proc = MagicMock()
        proc.returncode = 0
        proc.stdout = "PLAY: 8D HALER\n"
        proc.stderr = ""
        return proc

    with patch("scrabble_engine.macondo_client.subprocess.run", side_effect=fake_run):
        plays = macondo_bot_play(
            "board rack scores 0 lex ENABLE1;",
            bot_code="NO_LEAVE_BOT",
            cgp_bot_exe=fake_exe,
            macondo_data_dir=data_dir,
        )
    assert plays == ["8D HALER"]


def test_macondo_hasty_failure_preserves_empty_output_diagnostics(tmp_path: Path):
    macondo_exe = tmp_path / "macondo.exe"
    macondo_exe.write_text("", encoding="utf-8")
    macondo_cwd = tmp_path / "macondo"
    macondo_cwd.mkdir()
    lua_script = tmp_path / "hasty.lua"
    lua_script.write_text("", encoding="utf-8")
    failed = subprocess.CompletedProcess(
        args=[str(macondo_exe), f"script {lua_script.as_posix()}"],
        returncode=73,
        stdout="",
        stderr="",
    )

    with patch("scrabble_engine.macondo_client.subprocess.run", return_value=failed):
        try:
            macondo_hasty_play(
                "board rack scores 0 lex NWL23;",
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
            )
        except RuntimeError as error:
            message = str(error)
        else:
            raise AssertionError("a nonzero Macondo exit must be reported")

    assert "exited with code 73" in message
    assert f"cwd={macondo_cwd}" in message
    assert "stdout_tail=''" in message
    assert "stderr_tail=''" in message


def test_macondo_bot_seed_derivation_is_position_stable():
    master = "01" * 32
    cgp = "  15/15/15 rack/ 0/0 0 lex NWL23;  "

    seed = derive_macondo_bot_seed(master, cgp)

    assert seed == derive_macondo_bot_seed(master, cgp.strip())
    assert len(seed) == 64
    assert seed != derive_macondo_bot_seed(master, cgp + "ld english;")


def test_macondo_bot_play_uses_position_derived_seed(tmp_path: Path, monkeypatch):
    fake_exe = tmp_path / "macondo-cgp-bot-seeded.exe"
    fake_exe.write_text("", encoding="utf-8")
    data_dir = tmp_path / "macondo"
    data_dir.mkdir()
    master = "ab" * 32
    cgp = "position rack/ 0/0 0 lex NWL23;"
    captured = {}

    def fake_run(cmd, **kwargs):
        captured.update(kwargs["env"])
        proc = MagicMock()
        proc.returncode = 0
        proc.stdout = "PLAY: 8D HALER\n"
        proc.stderr = ""
        return proc

    monkeypatch.setenv("MACONDO_BOT_MASTER_SEED", master)
    monkeypatch.delenv("MACONDO_BOT_SEED", raising=False)
    with patch("scrabble_engine.macondo_client.subprocess.run", side_effect=fake_run):
        macondo_bot_play(
            cgp,
            bot_code="SIMMING_BOT",
            cgp_bot_exe=fake_exe,
            macondo_data_dir=data_dir,
        )

    assert captured["MACONDO_BOT_SEED"] == derive_macondo_bot_seed(master, cgp)
    assert "MACONDO_BOT_MASTER_SEED" not in captured


def test_cgp_bot_helper_path_can_select_seeded_runtime(tmp_path: Path, monkeypatch):
    helper = tmp_path / "seeded-helper.exe"
    monkeypatch.setenv("MACONDO_CGP_BOT_EXE", str(helper))

    assert cgp_bot_helper_path(tmp_path) == helper.resolve()


def test_no_leave_opponent_uses_cgp_bot_oracle():
    spec = get_macondo_opponent("macondo-no-leave")
    assert spec.bot_code == "NO_LEAVE_BOT"
    assert spec.oracle == CGP_BOT_ORACLE


def test_all_inventory_opponents_registered():
    for _code, opp_id in MACONDO_BOT_INVENTORY:
        spec = get_macondo_opponent(opp_id)
        assert spec.opponent_id == opp_id


def test_ladder_order_matches_inventory():
    assert LADDER_ORDER == tuple(opp_id for _c, opp_id in MACONDO_BOT_INVENTORY)


def test_level3_common_uses_cgp_helper():
    spec = get_macondo_opponent("macondo-level3-common")
    assert spec.bot_code == "LEVEL3_COMMON_WORD_BOT"
    assert spec.oracle == CGP_BOT_ORACLE


def test_elite_maps_to_simming_bot_code():
    spec = get_macondo_opponent("macondo-elite")
    assert spec.bot_code == "SIMMING_BOT"
    assert spec.opponent_id == "macondo-elite"


def test_cgp_bot_bridge_count():
    # Lua ``macondo-hasty`` is excluded; formal ``macondo-hasty-cgp`` is an extra CGP alias.
    assert len(iter_cgp_bot_opponents()) == len(MACONDO_BOT_INVENTORY)


def test_fast_panel_ready_cgp_opponents_exclude_simming():
    fast = iter_cgp_bot_opponents(panel_ready_only=True, fast_only=True)
    assert len(fast) == 11
    ids = {s.opponent_id for s in fast}
    assert "macondo-hasty-plus-eg" not in ids
    assert "macondo-simming" not in ids
    assert "macondo-elite" not in ids
    assert "macondo-level3-common" in ids


def test_hasty_plus_eg_not_panel_ready():
    spec = get_macondo_opponent("macondo-hasty-plus-eg")
    assert not spec.cgp_feasible


def test_require_cgp_bot_helper_missing(tmp_path: Path):
    macondo_dir = tmp_path / "macondo-v0.13.8"
    macondo_dir.mkdir()
    try:
        require_cgp_bot_helper(macondo_dir)
    except FileNotFoundError as exc:
        assert "macondo-cgp-bot" in str(exc)
    else:
        raise AssertionError("expected FileNotFoundError")


def test_ex043_cli_no_leave_missing_helper(tmp_path: Path):
    macondo_dir = tmp_path / "isolated" / "macondo-data"
    macondo_dir.mkdir(parents=True)
    (macondo_dir / "macondo.exe").write_text("", encoding="utf-8")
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
            "macondo-no-leave",
            "--macondo-dir",
            str(macondo_dir),
            "--json-out",
            str(json_out),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "cgp" in proc.stderr.lower() or "helper" in proc.stderr.lower()
