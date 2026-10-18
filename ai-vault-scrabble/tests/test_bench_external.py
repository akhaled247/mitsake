"""EX-042 external bench harness: seed guards, manifest, merge schema."""

import json
import subprocess
import sys
from pathlib import Path

from scripts.run_bench_external import build_seed_manifest, merge_external_scores

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_uses_held_out_ex042_block():
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=20,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="enable1",
    )
    assert manifest["game_seeds"] == list(range(20261681, 20261701))


def test_merge_external_produces_match_eval_summary_fields():
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=2,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="enable1",
    )
    games = [
        {"seed": 20261681, "score_search": 400, "score_opponent": 350},
        {"seed": 20261682, "score_search": 300, "score_opponent": 320},
    ]
    report = merge_external_scores(manifest, games, git_revision="abc123", wall_seconds=1.0)
    assert report["agent_a"] == "search"
    assert report["agent_b"] == "macondo"
    assert report["mean_spread"] == 15.0
    assert report["games"] == 2
    assert report["bench_external"] is True
    assert len(report["games_detail"]) == 2


def test_ex043_manifest_experiment_id_default():
    from scripts.ex043_macondo_panel import DEFAULT_EX_ID

    assert DEFAULT_EX_ID == "EX-043"


def test_cli_manifest_rejects_forbidden_seed():
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "run_bench_external.py"),
            "manifest",
            "--base-seed",
            "20261010",
            "--games",
            "1",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0


def test_cli_merge_roundtrip(tmp_path):
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=1,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="enable1",
    )
    man_path = tmp_path / "manifest.json"
    man_path.write_text(json.dumps(manifest), encoding="utf-8")
    scores_path = tmp_path / "scores.json"
    scores_path.write_text(
        json.dumps({"games": [{"seed": 20261681, "score_search": 410, "score_opponent": 400}]}),
        encoding="utf-8",
    )
    out_path = tmp_path / "merged.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "run_bench_external.py"),
            "merge",
            "--manifest",
            str(man_path),
            "--external-scores",
            str(scores_path),
            "--json-out",
            str(out_path),
            "--overwrite",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    merged = json.loads(out_path.read_text(encoding="utf-8"))
    assert merged["wins"] == 1
    assert merged["mean_spread"] == 10.0


def test_macondo_match_search_trials_override():
    from scrabble_engine.macondo_match import _search_agent

    agent = _search_agent(42, trials=8, candidates=5)
    assert agent.trials == 8
    assert agent.candidates == 5
