"""Fault-contained M760 fixed-root parallel allocator comparison."""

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
SEEDS = (20297200, 20297201, 20297202, 20297203, 20297204, 20297205, 20297206, 20297207)
TRIALS_BY_ARM = {
    "uniform_fixed12": (8, "parallel_uniform_fixed12"),
    "paired_fixed12": (8, "parallel_paired_sequential_halving"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--arm", required=True, choices=tuple(TRIALS_BY_ARM))
    parser.add_argument("--artifact-dir", type=Path, default=EXPERIMENTS / "M-760_data")
    args = parser.parse_args()
    if args.seed not in SEEDS:
        parser.error("seed must belong to the frozen M760 reservation")
    if not MACONDO_EXE.is_file() or not CGP_HELPER.is_file():
        parser.error("pinned Macondo v0.13.9 executable/helper is missing")

    trials, allocator = TRIALS_BY_ARM[args.arm]
    cluster_dir = (args.artifact_dir.resolve() / args.arm / str(args.seed))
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
        "--experiment-id", "M-760",
        "--search-trials", str(trials),
        "--search-candidates", "12",
        "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union",
        "--search-depth2-allocator", allocator,
        "--search-parallel-rollouts",
        "--json-out", str(panel_path),
        "--turn-jsonl-out", str(turns_path),
    ]
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "16"
    env["MACONDO_CGP_BOT_EXE"] = str(CGP_HELPER)
    env["EX043_OPPONENT_VERSION"] = f"Macondo-v0.13.9-SIMMING_BOT-M760-{args.arm}"
    started = time.perf_counter()
    cpu_by_pid: dict[int, float] = {}
    helper_pids: set[int] = set()

    def sample_cpu(proc: psutil.Process, *, is_helper: bool = False) -> None:
        try:
            times = proc.cpu_times()
            cpu_by_pid[proc.pid] = max(cpu_by_pid.get(proc.pid, 0.0), times.user + times.system)
            if is_helper:
                helper_pids.add(proc.pid)
        except psutil.Error:
            pass

    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
        parent = psutil.Process(process.pid)
        timed_out = False
        while process.poll() is None:
            try:
                sample_cpu(parent)
                for child in parent.children(recursive=True):
                    try:
                        is_helper = "macondo-cgp-bot-v0.13.9" in child.name().lower()
                        sample_cpu(child, is_helper=is_helper)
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
            time.sleep(0.01)
        process.wait()
        sample_cpu(parent)
        try:
            for child in parent.children(recursive=True):
                is_helper = "macondo-cgp-bot-v0.13.9" in child.name().lower()
                sample_cpu(child, is_helper=is_helper)
        except psutil.Error:
            pass
    elapsed = time.perf_counter() - started
    collector_pids = set(cpu_by_pid) - helper_pids
    parent_cpu = sum(cpu_by_pid[pid] for pid in collector_pids)
    helper_cpu = sum(cpu_by_pid[pid] for pid in helper_pids if pid in cpu_by_pid)
    turn_rows = (
        [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines()]
        if turns_path.exists() else []
    )
    turn_count = len(turn_rows)
    expected_helper_calls = sum(row.get("agent_id") == "macondo-simming" for row in turn_rows)
    panel = json.loads(panel_path.read_text(encoding="utf-8")) if panel_path.exists() else None
    turn_wall = []
    game_rows = (panel or {}).get("games_detail", [])
    if panel:
        for game in game_rows:
            turn_wall.extend(game.get("full_decision_wall_ms_by_decision", []))
    record = {
        "experiment_id": "M-760",
        "allocation_arm": args.arm,
        "search_depth2_allocator": allocator,
        "trials_per_candidate": trials,
        "seed_cluster": args.seed,
        "status": "TIMED_OUT" if timed_out else "COMPLETE" if process.returncode == 0 and panel else "FAILED",
        "exit_code": process.returncode,
        "cluster_wall_seconds": elapsed,
        "collector_process_cpu_seconds": parent_cpu,
        "collector_process_count_observed": len(collector_pids),
        "collector_cpu_measurement_valid": len(collector_pids) >= 2 and parent_cpu > 0.0,
        "macondo_helper_process_cpu_seconds": helper_cpu,
        "macondo_helper_process_count_observed": len(helper_pids),
        "macondo_helper_calls_expected_from_trace": expected_helper_calls,
        "macondo_helper_cpu_coverage_complete": len(helper_pids) == expected_helper_calls,
        "macondo_helper_cpu_measurement_valid": (
            len(helper_pids) == expected_helper_calls and helper_cpu > 0.0
        ),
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
