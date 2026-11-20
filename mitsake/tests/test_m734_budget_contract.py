"""M734 seed-free verification of the frozen Macondo helper budget contract."""
from pathlib import Path
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_opponents import cgp_bot_timeout_seconds, get_macondo_opponent


def test_m734_standard_profile_helper_budgets(monkeypatch):
    monkeypatch.delenv("MACONDO_CGP_BOT_TIMEOUT", raising=False)
    monkeypatch.delenv("MACONDO_CGP_BOT_TIMEOUT_SIM", raising=False)
    assert cgp_bot_timeout_seconds(get_macondo_opponent("macondo-hasty")) == 180.0
    assert cgp_bot_timeout_seconds(get_macondo_opponent("macondo-simming")) == 600.0


def test_m734_simming_budget_override_is_explicit(monkeypatch):
    monkeypatch.setenv("MACONDO_CGP_BOT_TIMEOUT_SIM", "600")
    assert cgp_bot_timeout_seconds(get_macondo_opponent("macondo-simming")) == 600.0


def test_m734_helper_receives_timeout_and_empty_success_is_rejected(tmp_path: Path):
    exe=tmp_path / "helper.exe"; exe.write_text("",encoding="utf-8")
    data=tmp_path / "data"; data.mkdir()
    captured={}
    def fake_run(cmd,**kwargs):
        captured.update(kwargs)
        result=MagicMock(); result.returncode=0; result.stdout=""; result.stderr=""
        return result
    with patch("scrabble_engine.macondo_client.subprocess.run",side_effect=fake_run):
        with pytest.raises(RuntimeError,match="missing PLAY line"):
            macondo_bot_play("public cgp",bot_code="SIMMING_BOT",cgp_bot_exe=exe,
                macondo_data_dir=data,timeout=600.0)
    assert captured["timeout"] == 600.0
    assert captured["env"]["MACONDO_BOT_TIMEOUT_SEC"] == "600"

def test_m734_helper_timeout_propagates_instead_of_becoming_a_move(tmp_path: Path):
    exe=tmp_path / "helper.exe"; exe.write_text("",encoding="utf-8")
    data=tmp_path / "data"; data.mkdir()
    seen={}
    def fake_run(cmd,**kwargs):
        seen["cgp_path"]=kwargs["env"]["CGP_FILE"]
        raise subprocess.TimeoutExpired(cmd,kwargs["timeout"])
    with patch("scrabble_engine.macondo_client.subprocess.run",side_effect=fake_run):
        with pytest.raises(subprocess.TimeoutExpired):
            macondo_bot_play("public cgp",bot_code="SIMMING_BOT",cgp_bot_exe=exe,
                macondo_data_dir=data,timeout=600.0)
    assert seen["cgp_path"]
    assert not Path(seen["cgp_path"]).exists()
