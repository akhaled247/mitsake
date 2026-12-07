"""Panel runner: seed guardrails and champion-default CLI wrapper."""

import json
import subprocess
import sys
from pathlib import Path

from scripts.run_strength_panel import _build_match_eval_cmd, panel_game_seeds, validate_panel_seeds

ROOT = Path(__file__).resolve().parents[1]


def test_held_out_panel_seeds_are_allowed():
    err = validate_panel_seeds(20261601, 40)
    assert err is None
    assert panel_game_seeds(20261601, 40) == list(range(20261601, 20261641))


def test_overfit_base_seed_is_rejected():
    err = validate_panel_seeds(20261010, 1)
    assert err is not None
    assert "20261010" in err


def test_ex031_seed_block_is_rejected():
    err = validate_panel_seeds(20261431, 2)
    assert err is not None


def test_cli_rejects_forbidden_base_seed():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "run_strength_panel.py"), "--games", "1", "--base-seed", "20261010"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "forbidden" in proc.stderr.lower() or "forbidden" in proc.stdout.lower()


def test_match_eval_command_uses_champion_defaults(tmp_path):
    import argparse

    out = tmp_path / "panel.json"
    ns = argparse.Namespace(
        games=2,
        base_seed=20261601,
        json_out=out,
        overwrite=False,
        lexicon="",
        search_rollout_depth=1,
    )
    cmd = _build_match_eval_cmd(ns)
    assert "scrabble_engine.match_eval" in cmd
    assert "--agent-a" in cmd and "search" in cmd
    assert "--search-reply-eval" in cmd and "max_score" in cmd
    assert "--search-rollout-utility" in cmd and "legacy" in cmd
    assert "--search-rollout-depth" in cmd and "1" in cmd
    assert cmd[cmd.index("--search-rollout-depth") + 1] == "1"
    assert cmd[cmd.index("--seed") + 1] == "20261601"
    assert cmd[cmd.index("--games") + 1] == "2"


def test_match_eval_command_forwards_search_rollout_depth(tmp_path):
    import argparse

    out = tmp_path / "panel.json"
    ns = argparse.Namespace(
        games=2,
        base_seed=20261601,
        json_out=out,
        overwrite=False,
        lexicon="",
        search_rollout_depth=2,
    )
    cmd = _build_match_eval_cmd(ns)
    assert cmd[cmd.index("--search-rollout-depth") + 1] == "2"
    assert "--search-reply-eval" in cmd and "max_score" in cmd
    assert "--search-rollout-utility" in cmd and "legacy" in cmd
    assert cmd[cmd.index("--candidates") + 1] == "6"
    assert cmd[cmd.index("--trials") + 1] == "4"


def test_main_success_when_match_eval_succeeds(tmp_path, monkeypatch):
    from scripts import run_strength_panel as rsp

    out = tmp_path / "panel.json"
    out.write_text(json.dumps({"games": [{"seed": 20261601}]}), encoding="utf-8")

    def fake_run(cmd, cwd, env=None):
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(rsp.subprocess, "run", fake_run)
    code = rsp.main(["--base-seed", "20261601", "--games", "1", "--json-out", str(out)])
    assert code == 0


def test_subprocess_env_sets_search_engine_and_native(monkeypatch):
    from scripts import run_strength_panel as rsp

    captured: dict = {}

    def fake_run(cmd, cwd, env=None):
        captured["env"] = dict(env or {})
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(rsp.subprocess, "run", fake_run)
    code = rsp.main(
        [
            "--base-seed",
            "20261601",
            "--games",
            "1",
            "--search-engine",
            "rust",
            "--native-movegen",
        ]
    )
    assert code == 0
    assert captured["env"]["SCRABBLE_ENGINE"] == "rust"
    assert captured["env"]["SCRABBLE_NATIVE"] == "1"


def test_main_forwards_search_rollout_depth(monkeypatch):
    from scripts import run_strength_panel as rsp

    captured: dict = {}

    def fake_run(cmd, cwd, env=None):
        captured["cmd"] = list(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(rsp.subprocess, "run", fake_run)
    code = rsp.main(
        [
            "--base-seed",
            "20261601",
            "--games",
            "1",
            "--search-rollout-depth",
            "2",
        ]
    )
    assert code == 0
    assert captured["cmd"][captured["cmd"].index("--search-rollout-depth") + 1] == "2"
