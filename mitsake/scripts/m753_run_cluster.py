"""Fault-contained two-game M753 seat-swap cluster runner with CPU telemetry."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MACONDO_ROOT = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_EXE = MACONDO_ROOT / "macondo.exe"
CGP_HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9.exe"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def cpu_seconds(process: psutil.Process) -> float | None:
    try:
        value = process.cpu_times()
        return value.user + value.system
    except psutil.Error:
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--artifact-dir", type=Path, default=EXPERIMENTS / "M-753_data")
    args = parser.parse_args()
    if args.seed not in (20297180, 20297181, 20297182, 20297183):
        parser.error("seed must belong to the frozen M753 reservation")
    if not MACONDO_EXE.is_file() or not CGP_HELPER.is_file():
        parser.error("pinned Macondo v0.13.9 executable/helper is missing")

    cluster_dir = (args.artifact_dir.resolve() / str(args.seed))
    cluster_dir.mkdir(parents=True, exist_ok=False)
    panel_path = cluster_dir / "panel.json"
    turns_path = cluster_dir / "turns.jsonl"
    stdout_path = cluster_dir / "stdout.log"
    stderr_path = cluster_dir / "stderr.log"
    cmd = [
        str(ROOT / ".venv" / "Scripts" / "python.exe"),
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(args.seed),
        "--games", "2",
        "--seat-swap-pairs",
        "--preserve-agent-racks",
        "--macondo-dir", str(MACONDO_ROOT),
        "--macondo-opponent", "macondo-simming",
        "--experiment-id", "M-753",
        "--search-trials", "8",
        "--search-candidates", "12",
        "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union",
        "--search-parallel-rollouts",
        "--json-out", str(panel_path),
        "--turn-jsonl-out", str(turns_path),
    ]
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "16"
    env["MACONDO_CGP_BOT_EXE"] = str(CGP_HELPER)
    env["EX043_OPPONENT_VERSION"] = "Macondo-v0.13.9-SIMMING_BOT-M753"
    started = time.perf_counter()
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
        parent = psutil.Process(process.pid)
        seen_children: dict[int, psutil.Process] = {}
        timed_out = False
        while process.poll() is None:
            try:
                for child in parent.children(recursive=True):
                    try:
                        if "macondo-cgp-bot-v0.13.9" in child.name().lower():
                            seen_children[child.pid] = child
                    except psutil.Error:
                        pass
            except psutil.Error:
                pass
            if time.perf_counter() - started >= 1800:
                timed_out = True
                try:
                    for child in parent.children(recursive=True):
                        child.kill()
                except psutil.Error:
                    pass
                process.kill()
                break
            time.sleep(0.05)
        process.wait()
    elapsed = time.perf_counter() - started
    parent_cpu = cpu_seconds(parent)
    helper_cpu = sum(cpu_seconds(child) or 0.0 for child in seen_children.values())
    turn_count = sum(1 for _ in turns_path.open("r", encoding="utf-8")) if turns_path.exists() else 0
    panel = json.loads(panel_path.read_text(encoding="utf-8")) if panel_path.exists() else None
    turn_wall = []
    game_rows = (panel or {}).get("games_detail", [])
    if panel:
        for game in game_rows:
            turn_wall.extend(game.get("full_decision_wall_ms_by_decision", []))
    record = {
        "experiment_id": "M-753",
        "seed_cluster": args.seed,
        "status": "TIMED_OUT" if timed_out else "COMPLETE" if process.returncode == 0 and panel else "FAILED",
        "exit_code": process.returncode,
        "cluster_wall_seconds": elapsed,
        "collector_process_cpu_seconds": parent_cpu,
        "macondo_helper_process_cpu_seconds": helper_cpu,
        "macondo_helper_process_count_observed": len(seen_children),
        "turn_trace_rows": turn_count,
        "per_game_wall_seconds": [g.get("wall_seconds") for g in game_rows],
        "mitsake_decision_wall_ms": turn_wall,
        "panel_path": str(panel_path) if panel else None,
        "turns_path": str(turns_path) if turns_path.exists() else None,
        "logs": {
            "stdout_sha256": sha256(stdout_path),
            "stderr_sha256": sha256(stderr_path),
        },
        "frozen_runtime": {
            "logical_cpus": psutil.cpu_count(logical=True),
            "mitsake_workers_requested": 16,
            "macondo_workers_expected": psutil.cpu_count(logical=True),
            "macondo_helper_sha256": sha256(CGP_HELPER),
            "macondo_exe_sha256": sha256(MACONDO_EXE),
            "macondo_kwg_sha256": sha256(MACONDO_ROOT / "data" / "lexica" / "gaddag" / "NWL23.kwg"),
            "macondo_klv2_sha256": sha256(MACONDO_ROOT / "data" / "lexica" / "gaddag" / "NWL23.klv2"),
            "mitsake_search_source_sha256": sha256(ROOT / "scrabble_native" / "src" / "search.rs"),
            "mitsake_agents_source_sha256": sha256(ROOT / "scrabble_engine" / "agents.py"),
        },
    }
    record_path = cluster_dir / "process_record.json"
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"seed": args.seed, "status": record["status"],
                      "cluster_wall_seconds": elapsed, "panel_path": record["panel_path"],
                      "process_record": str(record_path)}, indent=2))
    return 0 if record["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
