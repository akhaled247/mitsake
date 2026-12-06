"""One-shot Linux runner for the M900 preregistered 8-cluster panel."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import psutil

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / "mitsake"
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
EXPERIMENT = EXPERIMENTS / "M-900"
PREREG = EXPERIMENTS / "M-900_onepass_reduced-budget_preregistration.md"
RESERVATION = EXPERIMENTS / "M-900_seed_reservation.json"
FREEZE = EXPERIMENT / "source_freeze.json"
PREFLIGHT = EXPERIMENT / "preflight.json"
PROGRESS = EXPERIMENT / "progress.jsonl"
DATA = EXPERIMENT / "data"
PANEL = PACKAGE / "scripts" / "ex043_macondo_panel.py"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_SHELL = MACONDO / "macondo"
HELPER = REPO / ".tools" / "macondo-cgp-bot-linux"
MACONDO_SOURCE = REPO / ".tools" / "macondo-v0.13.9-context-bound"
LEXICON = PACKAGE / "lexicons" / "nwl23.txt"
KWG = MACONDO / "data" / "lexica" / "gaddag" / "NWL23.kwg"
KLV2 = MACONDO / "data" / "lexica" / "gaddag" / "NWL23.klv2"
MASTER_SEED = "3e55218b51ca677a15318ed775ea7ced9891f1ede45227c7a1d79fda247978a1"
SEEDS = tuple(range(20297488, 20297496))
ARM_WALL_LIMIT = 1900.0
CLUSTER_WALL_LIMIT = 3800.0
TOTAL_WALL_LIMIT = 8 * 60 * 60

SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m900_linux_runner.py",
    "mitsake/scripts/build_macondo_cgp_bot_linux.sh",
    "mitsake/scripts/build_macondo_shell_linux.sh",
    "mitsake/tests/test_agents.py",
    "mitsake/tests/test_macondo_cgp_bot.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-900_onepass_reduced-budget_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-900_seed_reservation.json",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tree_sha256(root: Path) -> str:
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
        rel = path.relative_to(root).as_posix().encode()
        h.update(len(rel).to_bytes(8, "big"))
        h.update(rel)
        h.update(bytes.fromhex(sha256(path)))
    return h.hexdigest()


def native_extension() -> Path:
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or spec.origin is None:
        raise RuntimeError("scrabble_native extension is not importable")
    return Path(spec.origin).resolve()


def source_payload() -> dict:
    paths = [REPO / rel for rel in SOURCE_FILES]
    paths.extend((LEXICON, KWG, KLV2, HELPER, MACONDO_SHELL, native_extension(),
                  REPO / ".tools" / "go-1.26.1" / "bin" / "go"))
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError(f"freeze inputs missing: {missing}")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds

    seed_error = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if seed_error:
        raise RuntimeError(seed_error)
    return {
        "experiment_id": "M-900",
        "status": "FROZEN_NOT_INVOKED",
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "source_hashes": {p.relative_to(REPO).as_posix(): sha256(p) for p in paths},
        "macondo_source_tree_sha256": tree_sha256(MACONDO_SOURCE),
        "macondo_helper_source_tree_sha256": tree_sha256(REPO / ".tools" / "macondo-cgp-bot-v0.13.9"),
        "macondo_source_upstream_pin": "Macondo v0.13.9 behavioral source as used by M794; full local tree hash above",
        "protocol_sha256": sha256(PREREG),
        "reservation_sha256": sha256(RESERVATION),
        "master_seed_sha256": hashlib.sha256(MASTER_SEED.encode()).hexdigest(),
        "seed_clusters": list(SEEDS),
        "arms": ["recompute_500ms", "cached_onepass_400ms"],
        "rules": "WESPA standard, NWL23, double going-out adjustment",
        "opponent": "pinned Macondo v0.13.9 SIMMING_BOT through Linux CGP helper",
        "threads": {"mitsake_search_processes": 1, "macondo_sim_threads": 4},
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "logical_cpu_count": psutil.cpu_count(logical=True),
            "physical_cpu_count": psutil.cpu_count(logical=False),
            "memory_bytes": psutil.virtual_memory().total,
        },
        "wall_limits_seconds": {
            "arm": ARM_WALL_LIMIT,
            "cluster": CLUSTER_WALL_LIMIT,
            "total": TOTAL_WALL_LIMIT,
        },
    }


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    current = source_payload()
    for key in ("git_head", "source_hashes", "macondo_source_tree_sha256",
                "macondo_helper_source_tree_sha256", "protocol_sha256",
                "reservation_sha256", "master_seed_sha256", "seed_clusters"):
        if frozen.get(key) != current.get(key):
            raise RuntimeError(f"frozen input changed: {key}")
    return frozen


def configured_agent(cached: bool, deadline: float, reserve: float):
    from scrabble_engine.macondo_match import _search_agent

    return _search_agent(
        0,
        candidates=12,
        trials=16,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        total_decision_deadline_ms=deadline,
        cooperative_movegen_deadline=True,
        decision_deadline_reserve_ms=reserve,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        search_cached_equity_rank_keys=cached,
    )


def preflight() -> dict:
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.macondo_opponents import macondo_shell_executable

    frozen = verify_freeze()
    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_NWL23_KLV2_PATH"] = str(KLV2)
    if not (HELPER.is_file() and os.access(HELPER, os.X_OK)):
        raise RuntimeError(f"Linux CGP helper is missing or not executable: {HELPER}")
    if not (MACONDO_SHELL.is_file() and os.access(MACONDO_SHELL, os.X_OK)):
        raise RuntimeError(f"Linux Macondo shell is missing or not executable: {MACONDO_SHELL}")
    if macondo_shell_executable(MACONDO) != MACONDO_SHELL:
        raise RuntimeError("panel did not resolve the frozen Linux Macondo executable")
    lex = get_cached_lexicon(default_lexicon_path())
    if lex.name.lower() != "nwl23":
        raise RuntimeError(f"default panel lexicon is {lex.name}, expected NWL23")
    _ensure_trie(lex)
    control = configured_agent(False, 500.0, 125.0)
    treatment = configured_agent(True, 400.0, 100.0)
    if (control.search_cached_equity_rank_keys, control.total_decision_deadline_ms,
        control.search_decision_deadline_reserve_ms) != (False, 500.0, 125.0):
        raise RuntimeError("control SearchAgent settings do not match preregistration")
    if (treatment.search_cached_equity_rank_keys, treatment.total_decision_deadline_ms,
        treatment.search_decision_deadline_reserve_ms) != (True, 400.0, 100.0):
        raise RuntimeError("treatment SearchAgent settings do not match preregistration")
    if not (LEXICON.is_file() and KWG.is_file() and KLV2.is_file()):
        raise RuntimeError("NWL23 files required by frozen panel are missing")
    if shutil.disk_usage(EXPERIMENTS).free < 4 * 1024**3:
        raise RuntimeError("less than 4 GiB free for raw panel traces")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds

    seed_error = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if seed_error:
        raise RuntimeError(seed_error)
    return {
        "experiment_id": "M-900",
        "preflight_pass": True,
        "game_invocations": 0,
        "seed_consumed": False,
        "source_freeze_valid": True,
        "lexicon": lex.name,
        "lexicon_word_count": len(lex),
        "arms": [
            {"arm": "recompute_500ms", "cached_equity_rank_keys": False,
             "deadline_ms": 500.0, "reserve_ms": 125.0},
            {"arm": "cached_onepass_400ms", "cached_equity_rank_keys": True,
             "deadline_ms": 400.0, "reserve_ms": 100.0},
        ],
        "macondo_shell": str(MACONDO_SHELL),
        "cgp_helper": str(HELPER),
        "source_freeze_sha256": sha256(FREEZE),
        "reservation_status": json.loads(RESERVATION.read_text())['status'],
    }


def panel_command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    trace_path = arm_dir / "helper_trace.jsonl"
    control = arm == "recompute_500ms"
    deadline, reserve = (500.0, 125.0) if control else (400.0, 100.0)
    cmd = [
        sys.executable, str(PANEL),
        "--base-seed", str(seed), "--games", "2", "--seat-swap-pairs", "--preserve-agent-racks",
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--experiment-id", f"M-900-{arm}", "--search-candidates", "12", "--search-trials", "16",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
        "--search-total-decision-deadline-ms", str(deadline),
        "--search-decision-deadline-reserve-ms", str(reserve),
        "--search-cooperative-movegen-deadline", "--search-candidate-pool", "equity_score_union",
        "--search-depth2-objective", "spread", "--search-exact-endgame-tile-threshold", "6",
        "--search-warmup-native", "--json-out", str(arm_dir / "panel.json"),
        "--turn-jsonl-out", str(arm_dir / "turns.jsonl"),
    ]
    if control:
        cmd.append("--search-recompute-equity-for-rank-comparisons")
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "MACONDO_CGP_BOT_EXE": str(HELPER),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
        "MACONDO_BOT_SIM_THREADS": "4",
        "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
        "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(trace_path),
        "MITSAKE_NWL23_KLV2_PATH": str(KLV2),
        "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M900",
        "GOMAXPROCS": "4",
    })
    env.pop("MACONDO_BOT_SEED", None)
    env.pop("MACONDO_BOT_DECISION_TIMEOUT_SEC", None)
    env.pop("MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC", None)
    return cmd, env


def cpu_seconds(process: psutil.Process) -> float:
    try:
        times = process.cpu_times()
        return times.user + times.system
    except psutil.Error:
        return 0.0


def check_arm(arm_dir: Path, seed: int, arm: str) -> dict:
    panel_path = arm_dir / "panel.json"
    turns_path = arm_dir / "turns.jsonl"
    trace_path = arm_dir / "helper_trace.jsonl"
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    turns = [json.loads(s) for s in turns_path.read_text(encoding="utf-8").splitlines() if s]
    traces = [json.loads(s) for s in trace_path.read_text(encoding="utf-8").splitlines() if s]
    expected_helpers = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    expected_cached_ranker = arm == "cached_onepass_400ms"
    expected_deadline, expected_reserve = (
        (500.0, 125.0) if arm == "recompute_500ms" else (400.0, 100.0)
    )
    outcomes_ok = (
        panel.get("experiment_id") == f"M-900-{arm}"
        and panel.get("seed") == seed
        and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M900"
        and panel.get("scheduled_games") == 2
        and panel.get("games") == 2
        and panel.get("truncated_games") == 0
        and len(panel.get("games_detail", [])) == 2
        and all(not game.get("truncated") and game.get("end_reason") != "turn_limit"
                for game in panel["games_detail"])
        and all(game.get("seed") == seed for game in panel["games_detail"])
        and panel.get("preserve_agent_racks") is True
        and panel.get("candidates") == 12
        and panel.get("trials") == 16
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_total_decision_deadline_ms") == expected_deadline
        and panel.get("search_decision_deadline_reserve_ms") == expected_reserve
        and panel.get("search_cached_equity_rank_keys") is expected_cached_ranker
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_depth2_objective") == "spread"
        and panel.get("search_parallel_rollouts") is False
        and panel.get("search_exact_endgame_tile_threshold") == 6
        and len(turns) > 0
        and all(row.get("seed") == seed for row in turns)
        and expected_helpers == len(traces)
        and all(
            row.get("returncode") == 0
            and row.get("timed_out") is False
            and row.get("cpu_limit_fired") is False
            and row.get("user_cpu_seconds", -1) >= 0
            and row.get("kernel_cpu_seconds", -1) >= 0
            for row in traces
        )
    )
    first_by_game: dict[int, dict] = {}
    for row in turns:
        first_by_game.setdefault(int(row["game_index"]), row)
    if set(first_by_game) != {0, 1}:
        outcomes_ok = False
    return {
        "integrity_pass": outcomes_ok,
        "turn_rows": len(turns),
        "expected_macondo_helper_calls": expected_helpers,
        "observed_macondo_helper_calls": len(traces),
        "successful_helper_calls": sum(row.get("returncode") == 0 for row in traces),
        "initial_state_fingerprints": {
            str(index): {
                key: row.get(key) for key in (
                    "initial_search_rack_fingerprint",
                    "initial_opponent_rack_fingerprint",
                    "initial_remaining_bag_fingerprint",
                )
            } for index, row in sorted(first_by_game.items())
        },
        "panel_path": str(panel_path),
        "stdout_sha256": sha256(arm_dir / "stdout.log"),
        "stderr_sha256": sha256(arm_dir / "stderr.log"),
    }


def append_progress(row: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def execute() -> dict:
    frozen = verify_freeze()
    check = json.loads(PREFLIGHT.read_text(encoding="utf-8"))
    if check.get("preflight_pass") is not True or check.get("source_freeze_sha256") != sha256(FREEZE):
        raise RuntimeError("M900 preflight record missing or stale")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != list(SEEDS):
        raise RuntimeError("M900 seed reservation state does not match frozen protocol")
    if DATA.exists() or PROGRESS.exists():
        raise RuntimeError("refusing to overwrite M900 run artifacts")
    DATA.mkdir(parents=True)
    reservation.update({"status": "IN_PROGRESS", "invoked_seeds": [], "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    run_started = time.monotonic()
    valid_clusters: list[dict] = []
    invoked: list[int] = []
    stop = "all clusters completed"
    for index, seed in enumerate(SEEDS):
        if time.monotonic() - run_started + CLUSTER_WALL_LIMIT > TOTAL_WALL_LIMIT:
            stop = "total wall bound would be exceeded by next cluster"
            break
        cluster_dir = DATA / str(seed)
        cluster_dir.mkdir(parents=False, exist_ok=False)
        invoked.append(seed)
        reservation["invoked_seeds"] = invoked
        RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
        order = ("recompute_500ms", "cached_onepass_400ms") if index % 2 == 0 else (
            "cached_onepass_400ms", "recompute_500ms"
        )
        arm_rows: dict[str, dict] = {}
        cluster_started = time.monotonic()
        failed = False
        for arm in order:
            arm_dir = cluster_dir / arm
            cmd, env = panel_command(seed, arm, cluster_dir)
            (arm_dir / "command.json").write_text(json.dumps({
                "argv": cmd,
                "cwd": str(PACKAGE),
                "environment_sha256": hashlib.sha256(json.dumps({k: env[k] for k in sorted(env) if k.startswith((
                    "SCRABBLE_", "MACONDO_", "MITSAKE_", "EX043_", "GOMAXPROCS"
                ))}, sort_keys=True).encode()).hexdigest(),
                "source_freeze_sha256": sha256(FREEZE),
                "experiment_id": f"M-900-{arm}",
                "seed": seed,
            }, indent=2) + "\n", encoding="utf-8")
            started = time.monotonic()
            process_cpu = 0.0
            timed_out = False
            with (arm_dir / "stdout.log").open("w", encoding="utf-8") as stdout, \
                    (arm_dir / "stderr.log").open("w", encoding="utf-8") as stderr:
                process = subprocess.Popen(cmd, cwd=PACKAGE, env=env, stdout=stdout, stderr=stderr)
                parent = psutil.Process(process.pid)
                while process.poll() is None:
                    process_cpu = max(process_cpu, cpu_seconds(parent))
                    if time.monotonic() - started >= ARM_WALL_LIMIT:
                        timed_out = True
                        try:
                            for child in parent.children(recursive=True):
                                child.kill()
                        except psutil.Error:
                            pass
                        process.kill()
                        break
                    time.sleep(0.05)
                return_code = process.wait()
                process_cpu = max(process_cpu, cpu_seconds(parent))
            elapsed = time.monotonic() - started
            (arm_dir / "process_record.json").write_text(json.dumps({
                "return_code": return_code,
                "timed_out": timed_out,
                "elapsed_seconds": elapsed,
                "panel_process_cpu_seconds": process_cpu,
                "arm_wall_limit_seconds": ARM_WALL_LIMIT,
            }, indent=2) + "\n", encoding="utf-8")
            try:
                record = check_arm(arm_dir, seed, arm)
            except Exception as exc:
                record = {"integrity_pass": False, "collector_error": repr(exc)}
            arm_rows[arm] = record
            arm_ok = return_code == 0 and not timed_out and record.get("integrity_pass") is True
            if not arm_ok:
                failed = True
                break
            if time.monotonic() - cluster_started >= CLUSTER_WALL_LIMIT:
                failed = True
                record["cluster_wall_limit_exceeded"] = True
                break
        pairing_ok = False
        if len(arm_rows) == 2 and all(row.get("integrity_pass") for row in arm_rows.values()):
            pairing_ok = all(
                arm_rows["recompute_500ms"]["initial_state_fingerprints"][game_index]
                == arm_rows["cached_onepass_400ms"]["initial_state_fingerprints"][game_index]
                for game_index in ("0", "1")
            )
        cluster_ok = not failed and len(arm_rows) == 2 and pairing_ok
        progress_row = {
            "experiment_id": "M-900",
            "seed": seed,
            "status": "INTEGRITY_PASS" if cluster_ok else "INTEGRITY_STOP",
            "arm_order": order,
            "arms": arm_rows,
            "initial_state_pairing_valid": pairing_ok,
            "elapsed_seconds": time.monotonic() - cluster_started,
            "integrity_only": True,
        }
        append_progress(progress_row)
        if cluster_ok:
            valid_clusters.append(progress_row)
            continue
        stop = "first integrity failure; no outcome analysis"
        break
    complete = len(valid_clusters) == len(SEEDS)
    status = "COMPLETE_UNANALYZED" if complete else "RETIRED_STOP"
    reservation.update({
        "status": status,
        "closed_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "invoked_seeds": invoked,
        "uninvoked_seeds_retired": [s for s in SEEDS if s not in invoked],
        "valid_clusters": len(valid_clusters),
        "stop_reason": stop,
        "outcome_analysis_performed": False,
    })
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    return {
        "experiment_id": "M-900",
        "status": status,
        "invoked_clusters": len(invoked),
        "valid_clusters": len(valid_clusters),
        "stop_reason": stop,
        "data_dir": str(DATA),
        "integrity_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze", action="store_true")
    group.add_argument("--preflight", action="store_true")
    group.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        if FREEZE.exists():
            raise SystemExit("refusing to overwrite M900 source freeze")
        if json.loads(RESERVATION.read_text())['status'] != "RESERVED_NOT_INVOKED":
            raise SystemExit("reservation must be unused when freezing")
        FREEZE.parent.mkdir(parents=True, exist_ok=True)
        FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"source_freeze": str(FREEZE), "sha256": sha256(FREEZE)}, indent=2))
        return 0
    if args.preflight:
        if PREFLIGHT.exists():
            raise SystemExit("refusing to overwrite M900 preflight record")
        result = preflight()
        PREFLIGHT.parent.mkdir(parents=True, exist_ok=True)
        PREFLIGHT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0
    result = execute()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "COMPLETE_UNANALYZED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
