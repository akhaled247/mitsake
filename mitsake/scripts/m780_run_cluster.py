"""Run one M780 paired four-game cluster; emit integrity/resource metadata only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MACONDO_ROOT = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_EXE = MACONDO_ROOT / "macondo.exe"
CGP_HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9.exe"
NATIVE_BINARY = REPO / ".tools" / "m780-native" / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
SEEDS = tuple(range(20297392, 20297420))
MASTER_SEED = "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe"
ARMS = ("spread", "empirical_win_prob")
ARM_ORDER = {
    seed: (ARMS if (seed - SEEDS[0]) % 2 == 0 else tuple(reversed(ARMS)))
    for seed in SEEDS
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _sample_cpu(proc: psutil.Process, cpu_by_pid: dict[int, float]) -> None:
    try:
        times = proc.cpu_times()
        cpu_by_pid[proc.pid] = max(cpu_by_pid.get(proc.pid, 0.0), times.user + times.system)
    except psutil.Error:
        pass


def panel_command(seed: int, arm: str, panel_path: Path, turns_path: Path) -> list[str]:
    return [
        str(ROOT / ".venv" / "Scripts" / "python.exe"),
        str(ROOT / "scripts" / "m780_panel_entry.py"),
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(seed), "--games", "2", "--seat-swap-pairs",
        "--preserve-agent-racks", "--macondo-dir", str(MACONDO_ROOT),
        "--macondo-opponent", "macondo-simming", "--experiment-id", f"M-780-{arm}",
        "--search-trials", "8", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union", "--search-parallel-rollouts",
        "--search-depth2-objective", arm, "--json-out", str(panel_path),
        "--turn-jsonl-out", str(turns_path),
    ]


def panel_environment(trace_path: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "MITSAKE_SEARCH_PARALLEL_WORKERS": "16",
        "MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS": "0",
        "MACONDO_CGP_BOT_EXE": str(CGP_HELPER),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
        "MACONDO_BOT_SIM_THREADS": "16",
        "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
        "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-M780-direct-telemetry",
        "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(trace_path),
        "M780_EXPECTED_NATIVE_EXTENSION": str(NATIVE_BINARY),
        "M780_EXPECTED_NATIVE_SHA256": sha256(NATIVE_BINARY),
    })
    env.pop("MITSAKE_SEARCH_TRACE_ROOT_WORK_NS", None)
    for key in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(key, None)
    return env


def run_arm(seed: int, arm: str, folder: Path) -> dict:
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    panel_path = arm_dir / "panel.json"
    turns_path = arm_dir / "turns.jsonl"
    trace_path = arm_dir / "direct_helper_processes.jsonl"
    stdout_path = arm_dir / "stdout.log"
    stderr_path = arm_dir / "stderr.log"
    cmd = panel_command(seed, arm, panel_path, turns_path)
    env = panel_environment(trace_path)

    started = time.perf_counter()
    cpu_by_pid: dict[int, float] = {}
    observed_helper_pids: set[int] = set()
    timed_out = False
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
        parent = psutil.Process(process.pid)
        while process.poll() is None:
            try:
                _sample_cpu(parent, cpu_by_pid)
                children = parent.children(recursive=True)
                for child in children:
                    try:
                        if "macondo-cgp-bot-v0.13.9" in child.name().lower():
                            observed_helper_pids.add(child.pid)
                        else:
                            _sample_cpu(child, cpu_by_pid)
                    except psutil.Error:
                        pass
            except psutil.Error:
                pass
            if time.perf_counter() - started >= 890:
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
        _sample_cpu(parent, cpu_by_pid)
        try:
            for child in parent.children(recursive=True):
                if "macondo-cgp-bot-v0.13.9" in child.name().lower():
                    observed_helper_pids.add(child.pid)
                else:
                    _sample_cpu(child, cpu_by_pid)
        except psutil.Error:
            pass

    elapsed = time.perf_counter() - started
    turn_rows = _read_jsonl(turns_path) if turns_path.is_file() else []
    expected_calls = sum(row.get("agent_id") == "macondo-simming" for row in turn_rows)
    trace_error = None
    try:
        trace_rows = _read_jsonl(trace_path)
    except (OSError, json.JSONDecodeError) as exc:
        trace_rows = []
        trace_error = repr(exc)
    identities = [(row.get("pid"), row.get("create_filetime_100ns")) for row in trace_rows]
    unique_identities = (
        len(set(identities)) == len(identities)
        and all(pid and created for pid, created in identities)
    )
    traces_valid = all(
        row.get("returncode") == 0
        and row.get("timed_out") is False
        and row.get("cpu_limit_fired") is False
        and row.get("exit_filetime_100ns", 0) >= row.get("create_filetime_100ns", 1)
        and row.get("kernel_cpu_seconds", -1) >= 0
        and row.get("user_cpu_seconds", -1) >= 0
        for row in trace_rows
    )
    helper_pids = {row.get("pid") for row in trace_rows if row.get("pid")}
    helper_cpu = sum(
        row.get("kernel_cpu_seconds", 0.0) + row.get("user_cpu_seconds", 0.0)
        for row in trace_rows
    )
    helper_coverage = (
        expected_calls > 0
        and len(trace_rows) == expected_calls
        and unique_identities
        and traces_valid
    )
    collector_pids = set(cpu_by_pid) - helper_pids - observed_helper_pids
    collector_cpu = sum(cpu_by_pid[pid] for pid in collector_pids)
    collector_cpu_valid = len(collector_pids) >= 2 and collector_cpu > 0
    panel = json.loads(panel_path.read_text(encoding="utf-8")) if panel_path.is_file() else None

    integrity_errors = []
    if timed_out:
        integrity_errors.append("arm_watchdog_timeout")
    if process.returncode != 0:
        integrity_errors.append("panel_nonzero_exit")
    if panel is None:
        integrity_errors.append("missing_panel")
    else:
        if panel.get("experiment_id") != f"M-780-{arm}" or panel.get("seed") != seed:
            integrity_errors.append("panel_identity_mismatch")
        if panel.get("games") != 2 or panel.get("scheduled_games") != 2 or panel.get("truncated_games") != 0:
            integrity_errors.append("seat_swap_pair_incomplete")
        if not panel.get("seat_swap_pairs") or not panel.get("preserve_agent_racks"):
            integrity_errors.append("seat_swap_or_rack_preservation_missing")
        if panel.get("lexicon") != "nwl23" or panel.get("opponent_bot") != "macondo-simming":
            integrity_errors.append("lexicon_or_opponent_mismatch")
        expected_objective = arm
        if panel.get("search_depth2_objective") != expected_objective:
            integrity_errors.append("objective_mismatch")
        package = {
            "candidates": 12,
            "trials": 8,
            "search_rollout_depth": 2,
            "search_rollout_depth_ms_cap": 6000,
            "search_candidate_pool": "equity_score_union",
            "search_parallel_rollouts": True,
            "search_parallel_root_policy": "legacy_fixed",
            "search_depth2_allocator": "uniform",
            "search_exact_endgame_tile_threshold": 6,
        }
        if any(panel.get(key) != value for key, value in package.items()):
            integrity_errors.append("package_mismatch")
    if not helper_coverage:
        integrity_errors.append("direct_helper_coverage_invalid")
    if not collector_cpu_valid:
        integrity_errors.append("collector_cpu_invalid")
    if len({row.get("game_index") for row in turn_rows}) != 2:
        integrity_errors.append("turn_game_indices_incomplete")
    if any(row.get("seed") != seed for row in turn_rows):
        integrity_errors.append("turn_seed_mismatch")

    status = "INTEGRITY_PASS" if not integrity_errors else "INTEGRITY_FAIL"
    record = {
        "experiment_id": "M-780",
        "arm": arm,
        "seed": seed,
        "status": "TIMED_OUT" if timed_out else "COMPLETE" if process.returncode == 0 and panel else "FAILED",
        "integrity_status": status,
        "integrity_errors": integrity_errors,
        "exit_code": process.returncode,
        "arm_wall_seconds": elapsed,
        "turn_trace_rows": len(turn_rows),
        "expected_helper_calls": expected_calls,
        "direct_helper_rows": len(trace_rows),
        "helper_coverage_valid": helper_coverage,
        "helper_cpu_seconds": helper_cpu,
        "helper_trace_error": trace_error,
        "helper_trace_sha256": sha256(trace_path) if trace_path.is_file() else None,
        "collector_process_count_observed": len(collector_pids),
        "collector_cpu_seconds": collector_cpu,
        "collector_cpu_measurement_valid": collector_cpu_valid,
        "panel_path": str(panel_path),
        "turns_path": str(turns_path),
        "helper_trace_path": str(trace_path),
        "stdout_sha256": sha256(stdout_path),
        "stderr_sha256": sha256(stderr_path),
        "runtime": {
            "mitsake_workers_requested": 16,
            "macondo_sim_threads": 16,
            "macondo_master_seed_sha256": hashlib.sha256(MASTER_SEED.encode()).hexdigest(),
            "macondo_helper_sha256": sha256(CGP_HELPER),
            "macondo_exe_sha256": sha256(MACONDO_EXE),
            "loaded_native_extension_sha256": sha256(NATIVE_BINARY),
        },
    }
    (arm_dir / "process_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--artifact-dir", type=Path, default=EXPERIMENTS / "M-780_data")
    parser.add_argument("--preflight", action="store_true", help="validate panel command without a game call")
    args = parser.parse_args()
    if args.seed not in SEEDS:
        parser.error("seed outside frozen M780 reservation")
    if not MACONDO_EXE.is_file() or not CGP_HELPER.is_file():
        parser.error("pinned Macondo v0.13.9 executable/helper missing")
    if not NATIVE_BINARY.is_file():
        parser.error("M780 native extension missing")
    if args.preflight:
        preview = EXPERIMENTS / "M-780_preflight_artifacts" / str(args.seed) / "spread"
        cmd = panel_command(args.seed, "spread", preview / "panel.json", preview / "turns.jsonl")
        cmd.append("--help")
        proc = subprocess.run(
            cmd, cwd=ROOT, env=panel_environment(preview / "helper.jsonl"),
            capture_output=True, text=True, timeout=30,
        )
        result = {
            "experiment_id": "M-780", "preflight_pass": proc.returncode == 0,
            "seed_consumed": False, "game_invocations": 0,
            "runner_exit_code": proc.returncode,
            "runner_path": str(Path(__file__).resolve()), "argv": cmd, "cwd": str(ROOT),
            "native_extension_sha256": sha256(NATIVE_BINARY),
            "stdout_sha256": hashlib.sha256(proc.stdout.encode()).hexdigest(),
            "stderr_sha256": hashlib.sha256(proc.stderr.encode()).hexdigest(),
        }
        print(json.dumps(result, sort_keys=True))
        return 0 if result["preflight_pass"] else 2
    cluster_dir = args.artifact_dir.resolve() / str(args.seed)
    cluster_dir.mkdir(parents=True, exist_ok=False)

    arm_records = []
    for arm in ARM_ORDER[args.seed]:
        arm_records.append(run_arm(args.seed, arm, cluster_dir))

    # Same seed must reproduce the initial public state/racks in each arm; only
    # later trajectories may diverge after the different objective selects.
    fingerprints = {}
    fingerprint_fields = (
        "initial_search_rack_fingerprint",
        "initial_opponent_rack_fingerprint",
        "initial_remaining_bag_fingerprint",
    )
    for arm in ARMS:
        turns = _read_jsonl(cluster_dir / arm / "turns.jsonl")
        per_game = {}
        for game_index in (0, 1):
            game_rows = [row for row in turns if row.get("game_index") == game_index]
            per_game[game_index] = {}
            for key in fingerprint_fields:
                values = {row.get(key) for row in game_rows if row.get(key)}
                per_game[game_index][key] = next(iter(values)) if len(values) == 1 else None
        fingerprints[arm] = per_game
    pairing_ok = (
        fingerprints["spread"] == fingerprints["empirical_win_prob"]
        and all(value is not None for arm in fingerprints.values()
                for game in arm.values() for value in game.values())
    )

    errors = []
    if not pairing_ok:
        errors.append("cross_arm_initial_state_fingerprint_mismatch")
    if any(row["integrity_status"] != "INTEGRITY_PASS" for row in arm_records):
        errors.append("arm_integrity_failed")
    record = {
        "experiment_id": "M-780",
        "seed": args.seed,
        "status": "INTEGRITY_PASS" if not errors else "INTEGRITY_FAIL",
        "integrity_errors": errors,
        "arm_order": list(ARM_ORDER[args.seed]),
        "cross_arm_initial_state_pairing_valid": pairing_ok,
        "arms": arm_records,
    }
    (cluster_dir / "process_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    # No scores, outcomes, or per-arm performance values are emitted before the
    # full collection is complete.
    print(json.dumps({"seed": args.seed, "status": record["status"], "arm_order": record["arm_order"],
                      "arm_integrity": [row["integrity_status"] for row in arm_records]}, sort_keys=True))
    return 0 if record["status"] == "INTEGRITY_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
