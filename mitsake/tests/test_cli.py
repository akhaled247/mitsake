import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TINY = ROOT / "tests" / "data" / "tiny.txt"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "scrabble_engine", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_cli_new_show_pass_and_selfplay(tmp_path: Path):
    saved = tmp_path / "game.json"
    created = run("new", "--lexicon", str(TINY), "--seed", "1", "--out", str(saved))
    assert created.returncode == 0, created.stderr
    assert "P0" in created.stdout
    shown = run("show", "--game", str(saved))
    assert shown.returncode == 0, shown.stderr
    assert "bag" in shown.stdout
    listed = run("moves", "--game", str(saved), "--limit", "5")
    assert listed.returncode == 0, listed.stderr
    rejected = run("score", "--game", str(saved), "--at", "8D", "--word", "QQ")
    assert rejected.returncode == 2
    assert "error:" in rejected.stderr
    passed = run("pass", "--game", str(saved))
    assert passed.returncode == 0, passed.stderr
    series = run(
        "selfplay",
        "--lexicon", str(TINY),
        "--games", "2",
        "--seed", "1",
        "--agent-a", "greedy",
        "--agent-b", "random",
        "--show",
    )
    assert series.returncode == 0, series.stderr
    report = json.loads(series.stdout[series.stdout.index("{") :])
    assert report["games"] == 2
    assert report["lexicon_size"] == len(TINY.read_text().split())
