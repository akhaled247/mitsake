"""Run one paired M788 cluster with direct CPU and clock-integrity records."""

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
sys.path.insert(0, str(ROOT))
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MACONDO_ROOT = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_EXE = MACONDO_ROOT / "macondo.exe"
CGP_HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9.exe"
NATIVE_BINARY = ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
FREEZE = EXPERIMENTS / "M-788_source_freeze.json"
SEEDS = tuple(range(20297451, 20297456))
ARMS = ("game_time_fixed", "game_time_bank")
ARM_ORDERS = (ARMS, tuple(reversed(ARMS)))
ARM_ORDER = {seed: ARM_ORDERS[(seed - SEEDS[0]) % 2] for seed in SEEDS}
MASTER_SEED = hashlib.sha256(b"M788-Macondo-v0.13.9-SIMMING-one-worker").hexdigest()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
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
        str(ROOT / "scripts" / "m788_panel_entry.py"),
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(seed), "--games", "2", "--seat-swap-pairs",
        "--preserve-agent-racks", "--macondo-dir", str(MACONDO_ROOT),
        "--macondo-opponent", "macondo-simming", "--experiment-id", f"M-788-{arm}",
        "--search-trials", "64", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
        "--search-clock-policy", arm, "--search-warmup-native",
        "--search-cooperative-movegen-deadline",
        "--search-exact-endgame-tile-threshold", "6",
        "--json-out", str(panel_path), "--turn-jsonl-out", str(turns_path),
    ]


def panel_environment(trace_path: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "SCRABBLE_ENGINE": "rust",
            "MACONDO_CGP_BOT_EXE": str(CGP_HELPER),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
            "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-M788-one-worker",
            "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(trace_path),
            "M788_EXPECTED_NATIVE_EXTENSION": str(NATIVE_BINARY),
            "M788_EXPECTED_NATIVE_SHA256": sha256(NATIVE_BINARY),
        }
    )
    env.pop("MITSAKE_SEARCH_PARALLEL_WORKERS", None)
    env.pop("MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS", None)
    return env


def _arm_integrity(panel: dict, arm: str, seed: int, turn_rows: list[dict]) -> list[str]:
    errors: list[str] = []
    diagnostics = panel.get("search_diagnostics", {})
    if panel.get("experiment_id") != f"M-788-{arm}" or panel.get("seed") != seed:
        errors.append("panel_identity_mismatch")
    if panel.get("games") != 2 or panel.get("scheduled_games") != 2 or panel.get("truncated_games") != 0:
        errors.append("seat_swap_pair_incomplete")
    if not panel.get("seat_swap_pairs") or not panel.get("preserve_agent_racks"):
        errors.append("seat_swap_or_rack_preservation_missing")
    if panel.get("lexicon") != "nwl23" or panel.get("opponent_bot") != "macondo-simming":
        errors.append("lexicon_or_opponent_mismatch")
    package = {
        "candidates": 12,
        "trials": 64,
        "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 6000,
        "search_candidate_pool": "equity_score_union",
        "search_parallel_rollouts": False,
        "search_depth2_objective": "spread",
        "search_clock_policy": arm,
        "search_exact_endgame_tile_threshold": 6,
    }
    if any(panel.get(key) != value for key, value in package.items()):
        errors.append("frozen_package_mismatch")
    if diagnostics.get("game_time_bank_games") != 2:
        errors.append("per_game_time_bank_diagnostics_missing")
    if diagnostics.get("game_time_bank_initial_ms_total") != 144000:
        errors.append("game_budget_reset_or_report_mismatch")
    if diagnostics.get("game_time_bank_overrun_ms_total") != 0:
        errors.append("game_budget_overrun")
    if any(value > 0 for value in diagnostics.get("game_time_bank_decision_overruns_ms", [])):
        errors.append("decision_deadline_overrun")
    caps = diagnostics.get("game_time_bank_assigned_caps_ms", [])
    trial_budgets = diagnostics.get("game_time_bank_assigned_trial_budgets", [])
    if not caps or not trial_budgets or len(caps) != len(trial_budgets):
        errors.append("clock_trajectory_missing")
    elif arm == "game_time_fixed":
        if any(cap > 6000 for cap in caps) or any(trials != 64 for trials in trial_budgets):
            errors.append("fixed_control_budget_mismatch")
    elif any(cap > 12000 for cap in caps) or any(not 4 <= trials <= 128 for trials in trial_budgets):
        errors.append("bank_treatment_budget_mismatch")
    if any(row.get("seed") != seed for row in turn_rows):
        errors.append("turn_seed_mismatch")
    if {row.get("game_index") for row in turn_rows} != {0, 1}:
        errors.append("turn_game_indices_incomplete")
    return errors


def run_arm(seed: int, arm: str, cluster_dir: Path) -> dict:
    arm_dir = cluster_dir / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    panel_path = arm_dir / "panel.json"
    turns_path = arm_dir / "turns.jsonl"
    trace_path = arm_dir / "direct_helper_processes.jsonl"
    stdout_path, stderr_path = arm_dir / "stdout.log", arm_dir / "stderr.log"
    cmd = panel_command(seed, arm, panel_path, turns_path)
    env = panel_environment(trace_path)
    env_hash = hashlib.sha256(json.dumps(env, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    cpu_by_pid: dict[int, float] = {}
    observed_helper_pids: set[int] = set()
    began = time.perf_counter()
    timed_out = False
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
        root = psutil.Process(proc.pid)
        while proc.poll() is None:
            _sample_cpu(root, cpu_by_pid)
            try:
                children = root.children(recursive=True)
            except psutil.Error:
                children = []
            for child in children:
                try:
                    if "macondo-cgp-bot-v0.13.9" in child.name().lower():
                        observed_helper_pids.add(child.pid)
                    else:
                        _sample_cpu(child, cpu_by_pid)
                except psutil.Error:
                    continue
            if time.perf_counter() - began >= 1800:
                timed_out = True
                for child in children:
                    try:
                        child.kill()
                    except psutil.Error:
                        pass
                proc.kill()
                break
            time.sleep(0.02)
        proc.wait()
        _sample_cpu(root, cpu_by_pid)
    elapsed = time.perf_counter() - began
    turns = read_jsonl(turns_path) if turns_path.is_file() else []
    expected_helpers = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    trace_error = None
    try:
        trace = read_jsonl(trace_path)
    except (OSError, json.JSONDecodeError) as exc:
        trace, trace_error = [], repr(exc)
    helper_ids = [(row.get("pid"), row.get("create_filetime_100ns")) for row in trace]
    unique_helpers = len(set(helper_ids)) == len(helper_ids) and all(pid and created for pid, created in helper_ids)
    trace_valid = all(
        row.get("returncode") == 0
        and row.get("timed_out") is False
        and row.get("cpu_limit_fired") is False
        and row.get("kernel_cpu_seconds", -1) >= 0
        and row.get("user_cpu_seconds", -1) >= 0
        for row in trace
    )
    helper_cpu = sum(row.get("kernel_cpu_seconds", 0.0) + row.get("user_cpu_seconds", 0.0) for row in trace)
    helper_coverage = expected_helpers > 0 and len(trace) == expected_helpers and unique_helpers and trace_valid
    helper_pids = {row.get("pid") for row in trace if row.get("pid")}
    collector_pids = set(cpu_by_pid) - helper_pids - observed_helper_pids
    collector_cpu = sum(cpu_by_pid[pid] for pid in collector_pids)
    cpu_valid = len(collector_pids) >= 1 and collector_cpu > 0
    panel = json.loads(panel_path.read_text(encoding="utf-8")) if panel_path.is_file() else None
    errors = ["arm_watchdog_timeout"] if timed_out else []
    if proc.returncode != 0:
        errors.append("panel_nonzero_exit")
    if panel is None:
        errors.append("missing_panel")
    else:
        errors.extend(_arm_integrity(panel, arm, seed, turns))
    if not helper_coverage:
        errors.append("direct_helper_cpu_coverage_invalid")
    if not cpu_valid:
        errors.append("mitsake_process_cpu_coverage_invalid")
    record = {
        "experiment_id": "M-788", "arm": arm, "seed": seed,
        "status": "INTEGRITY_PASS" if not errors else "INTEGRITY_FAIL",
        "integrity_errors": errors, "exit_code": proc.returncode,
        "arm_wall_seconds": elapsed, "mitsake_process_cpu_seconds": collector_cpu,
        "macondo_helper_cpu_seconds": helper_cpu,
        "whole_process_tree_cpu_seconds": collector_cpu + helper_cpu,
        "collector_process_count": len(collector_pids),
        "helper_expected_calls": expected_helpers, "helper_records": len(trace),
        "helper_coverage_valid": helper_coverage, "helper_trace_error": trace_error,
        "turn_rows": len(turns), "panel_path": str(panel_path), "turns_path": str(turns_path),
        "helper_trace_path": str(trace_path), "stdout_path": str(stdout_path), "stderr_path": str(stderr_path),
        "stdout_sha256": sha256(stdout_path), "stderr_sha256": sha256(stderr_path),
        "argv": cmd, "cwd": str(ROOT), "environment_sha256": env_hash,
        "runtime": {
            "mitsake_workers": 1, "macondo_sim_threads": 1,
            "macondo_master_seed_sha256": hashlib.sha256(MASTER_SEED.encode()).hexdigest(),
            "macondo_helper_sha256": sha256(CGP_HELPER), "macondo_exe_sha256": sha256(MACONDO_EXE),
            "native_extension_sha256": sha256(NATIVE_BINARY),
            "kwg_sha256": sha256(MACONDO_ROOT / "data" / "lexica" / "gaddag" / "NWL23.kwg"),
            "klv2_sha256": sha256(MACONDO_ROOT / "data" / "lexica" / "gaddag" / "NWL23.klv2"),
        },
    }
    (arm_dir / "process_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--artifact-dir", type=Path, default=EXPERIMENTS / "M-788_data")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if args.seed not in SEEDS:
        parser.error("seed outside frozen M788 reservation")
    if not all(path.is_file() for path in (MACONDO_EXE, CGP_HELPER, NATIVE_BINARY)):
        parser.error("pinned Macondo or native extension artifact is missing")
    if args.preflight:
        os.environ["MACONDO_CGP_BOT_EXE"] = str(CGP_HELPER)
        from scrabble_engine.agents import SearchAgent
        from scrabble_engine.benchmark_seeds import validate_panel_seeds
        from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
        from scrabble_engine.native_bridge import _ensure_trie

        err = validate_panel_seeds(args.seed, len(SEEDS))
        if err:
            raise SystemExit(err)
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        _ensure_trie(lexicon)
        arm_checks = []
        for arm in ARMS:
            agent = SearchAgent(
                candidates=12, trials=64, rollout_depth=2, rollout_depth_ms_cap=6000,
                candidate_pool="equity_score_union", search_clock_policy=arm,
                search_cooperative_movegen_deadline=True,
            )
            arm_checks.append(
                {"arm": arm, "native_enabled": True, "workers": 1,
                 "bank_initial_ms": agent.game_time_bank.initial_ms,
                 "base_decision_ms": agent.game_time_bank.base_decision_ms,
                 "max_decision_ms": agent.game_time_bank.max_decision_ms,
                 "cooperative_deadline": agent.search_cooperative_movegen_deadline,
                 "reserve_ms": agent.search_decision_deadline_reserve_ms}
            )
        cli_checks = []
        for arm in ARMS:
            preview_dir = args.artifact_dir.resolve() / "M-788_preflight" / arm
            cmd = panel_command(
                args.seed, arm, preview_dir / "panel.json", preview_dir / "turns.jsonl"
            )
            cmd.append("--help")
            env = panel_environment(preview_dir / "helper.jsonl")
            checked = subprocess.run(
                cmd, cwd=ROOT, env=env, text=True, capture_output=True, timeout=30,
            )
            cli_checks.append({
                "arm": arm, "returncode": checked.returncode, "argv": cmd,
                "stdout_sha256": hashlib.sha256(checked.stdout.encode()).hexdigest(),
                "stderr_sha256": hashlib.sha256(checked.stderr.encode()).hexdigest(),
            })
        preflight_pass = (
            len(arm_checks) == 2
            and all(row["native_enabled"] and row["workers"] == 1
                    and row["bank_initial_ms"] == 72000
                    and row["reserve_ms"] == 250
                    for row in arm_checks)
            and all(row["returncode"] == 0 for row in cli_checks)
        )
        print(json.dumps({
            "experiment_id": "M-788", "preflight_pass": preflight_pass,
            "seed_consumed": False, "game_invocations": 0,
            "runner_path": str(Path(__file__).resolve()), "arm_checks": arm_checks,
            "cli_checks": cli_checks,
            "native_extension": str(NATIVE_BINARY), "native_sha256": sha256(NATIVE_BINARY),
            "macondo_exe_sha256": sha256(MACONDO_EXE), "helper_sha256": sha256(CGP_HELPER),
        }, sort_keys=True))
        return 0

    cluster_dir = args.artifact_dir.resolve() / str(args.seed)
    cluster_dir.mkdir(parents=True, exist_ok=False)
    arms = []
    for arm in ARM_ORDER[args.seed]:
        arm_record = run_arm(args.seed, arm, cluster_dir)
        arms.append(arm_record)
        if arm_record["status"] != "INTEGRITY_PASS":
            record = {
                "experiment_id": "M-788", "seed": args.seed,
                "status": "INTEGRITY_FAIL", "integrity_errors": ["arm_integrity_failure"],
                "arm_order": list(ARM_ORDER[args.seed]), "executed_arms": [row["arm"] for row in arms],
                "cross_arm_initial_state_pairing_valid": None, "arms": arms,
                "stop_rule": "stopped immediately after first arm integrity failure",
            }
            (cluster_dir / "process_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"seed": args.seed, "status": "INTEGRITY_FAIL",
                              "executed_arms": record["executed_arms"],
                              "arm_integrity": [row["status"] for row in arms]}, sort_keys=True))
            return 1
    fingerprints: dict[str, dict[int, dict[str, str | None]]] = {}
    fields = (
        "initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
        "initial_remaining_bag_fingerprint",
    )
    for arm in ARMS:
        rows = read_jsonl(cluster_dir / arm / "turns.jsonl")
        fingerprints[arm] = {}
        for game_index in (0, 1):
            game_rows = [row for row in rows if row.get("game_index") == game_index]
            fingerprints[arm][game_index] = {}
            for field in fields:
                values = {row.get(field) for row in game_rows if row.get(field)}
                fingerprints[arm][game_index][field] = next(iter(values)) if len(values) == 1 else None
    paired = all(fingerprints[ARMS[0]] == fingerprints[arm] for arm in ARMS[1:]) and all(
        value is not None for arm in fingerprints.values() for game in arm.values() for value in game.values()
    )
    errors = []
    if not paired:
        errors.append("cross_arm_initial_state_mismatch")
    if any(arm["status"] != "INTEGRITY_PASS" for arm in arms):
        errors.append("arm_integrity_failure")
    record = {
        "experiment_id": "M-788", "seed": args.seed,
        "status": "INTEGRITY_PASS" if not errors else "INTEGRITY_FAIL",
        "integrity_errors": errors, "arm_order": list(ARM_ORDER[args.seed]),
        "cross_arm_initial_state_pairing_valid": paired, "arms": arms,
    }
    path = cluster_dir / "process_record.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"seed": args.seed, "status": record["status"],
                      "arm_order": record["arm_order"],
                      "arm_integrity": [arm["status"] for arm in arms]}, sort_keys=True))
    return 0 if record["status"] == "INTEGRITY_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
