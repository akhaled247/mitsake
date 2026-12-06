"""One-shot runner for the preregistered M914 six-ply late-depth screen."""
from __future__ import annotations

import argparse
from collections import Counter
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
EXPERIMENT = EXPERIMENTS / "M-914"
PREREG = EXPERIMENTS / "M-914_six_ply_late_depth_preregistration.md"
RESERVATION = EXPERIMENTS / "M-914_seed_reservation.json"
MASTER_SEED_FILE = EXPERIMENTS / "M-914_master_seed.txt"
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
MASTER_SEED = MASTER_SEED_FILE.read_text(encoding="ascii").strip()
SEEDS = tuple(range(20297684, 20297696))
ARMS = ("fixed_depth2_parallel12x8", "adaptive6_parallel12x8")
ARM_CONFIG = {
    "fixed_depth2_parallel12x8": {"cached": True, "deadline": None, "reserve": 0.0,
                            "allocator": "uniform", "candidates": 12, "trials": 8, "adaptive": False},
    "adaptive6_parallel12x8": {"cached": True, "deadline": None, "reserve": 0.0,
                            "allocator": "uniform", "candidates": 12, "trials": 8, "adaptive": True},
}
MAX_ROOTS = 24
TRIALS_PER_ROOT = 8
ARM_WALL_LIMIT = 3600.0
CLUSTER_WALL_LIMIT = 7200.0
TOTAL_WALL_LIMIT = 24 * 60 * 60

SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/decision_trace.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m914_six_ply_late_depth_runner.py",
    "mitsake/scripts/analyze_m914.py",
    "mitsake/tests/test_agents.py",
    "mitsake/tests/test_bench_external.py",
    "mitsake/tests/test_decision_trace.py",
    "mitsake/tests/test_macondo_cgp_bot.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-914_six_ply_late_depth_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-914_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-914_master_seed.txt",
    "ai-vault-scrabble/AI_Vault/experiments/M-911/protocol_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-911/protocol_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-914_six_ply_cloud_pilot.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-913/disposition.md",
    "mitsake/tests/test_depth2_rollout.py",
    "mitsake/tests/test_rust_union_candidate_parity.py",
    "docs/plan/benchmark-seeds.md",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tree_sha256(root: Path) -> str:
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()
                       and ".git" not in p.parts and "__pycache__" not in p.parts
                       and p.suffix != ".pyc"):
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
        "experiment_id": "M-914",
        "status": "FROZEN_NOT_INVOKED",
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "source_hashes": {p.relative_to(REPO).as_posix(): sha256(p) for p in paths},
        "macondo_source_tree_sha256": tree_sha256(MACONDO_SOURCE),
        "macondo_helper_source_tree_sha256": tree_sha256(REPO / ".tools" / "macondo-cgp-bot-v0.13.9"),
        "engine_source_tree_sha256": tree_sha256(PACKAGE / "scrabble_engine"),
        "native_source_tree_sha256": tree_sha256(PACKAGE / "scrabble_native" / "src"),
        "protocol_sha256": sha256(PREREG),
        "reservation_sha256": sha256(RESERVATION),
        "master_seed_sha256": hashlib.sha256(MASTER_SEED.encode()).hexdigest(),
        "seed_clusters": list(SEEDS),
        "arms": {arm: ARM_CONFIG[arm] for arm in ARMS},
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
        "wall_limits_seconds": {"arm": ARM_WALL_LIMIT, "cluster": CLUSTER_WALL_LIMIT,
                                 "total": TOTAL_WALL_LIMIT},
    }


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    current = source_payload()
    for key in ("git_head", "source_hashes", "macondo_source_tree_sha256",
                "macondo_helper_source_tree_sha256", "engine_source_tree_sha256",
                "native_source_tree_sha256", "protocol_sha256",
                "reservation_sha256", "master_seed_sha256", "seed_clusters",
                "arms", "runtime", "wall_limits_seconds"):
        if frozen.get(key) != current.get(key):
            raise RuntimeError(f"frozen input changed: {key}")
    return frozen


def configured_agent(cached: bool, deadline: float, reserve: float, allocator: str,
                     candidates: int, trials: int, *, adaptive: bool = False,
                     decision_trace: bool = False):
    from scrabble_engine.macondo_match import _search_agent
    return _search_agent(
        0, candidates=candidates, trials=trials, rollout_depth=2, rollout_depth_ms_cap=6000.0,
        total_decision_deadline_ms=deadline, cooperative_movegen_deadline=False,
        decision_deadline_reserve_ms=reserve, exact_endgame_tile_threshold=6,
        reply_eval="max_score", rollout_utility="legacy", candidate_pool="equity_score_union",
        search_cached_equity_rank_keys=cached, search_depth2_allocator=allocator,
        search_parallel_rollouts=True, search_parallel_root_policy="legacy_fixed",
        search_adaptive_late_game_depth=adaptive, search_adaptive_late_game_depth_plies=6,
        decision_trace=decision_trace,
    )


def validate_seedless_pilot() -> dict:
    pilot = json.loads((EXPERIMENTS / "M-914_six_ply_cloud_pilot.json").read_text())
    rows = pilot.get("rows", [])
    if (pilot.get("lexicon") != "nwl23" or pilot.get("word_count") != 196601
            or len(rows) != 6 or set(pilot.get("unseen_counts", [])) != set(range(9, 15))
            or pilot.get("requested_workers") != 4
            or any(not row.get("root_parity") or not row.get("control", {}).get("legal")
                   or not row.get("treatment", {}).get("legal")
                   or row.get("control", {}).get("depth_used") != 2
                   or row.get("treatment", {}).get("depth_used") != 6
                   or row.get("treatment", {}).get("trace_depth") != 6
                   or row.get("treatment", {}).get("trace_unseen") != row.get("unseen")
                   or row.get("treatment", {}).get("cap_hit")
                   or row.get("treatment", {}).get("fallback_trials")
                   or row.get("treatment", {}).get("workers") != 4 for row in rows)):
        raise RuntimeError("M914 six-ply seedless pilot failed its frozen feasibility criteria")
    return pilot


def preflight() -> dict:
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.macondo_opponents import macondo_shell_executable
    verify_freeze()
    cli_help = subprocess.run([sys.executable, str(PANEL), "--help"],
                              cwd=PACKAGE, capture_output=True, text=True, check=False)
    if cli_help.returncode != 0 or "--search-parallel-rollouts" not in cli_help.stdout:
        raise RuntimeError("panel CLI does not expose parallel rollouts")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_NWL23_KLV2_PATH"] = str(KLV2)
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    if not (HELPER.is_file() and os.access(HELPER, os.X_OK)):
        raise RuntimeError(f"Linux CGP helper missing or not executable: {HELPER}")
    if not (MACONDO_SHELL.is_file() and os.access(MACONDO_SHELL, os.X_OK)):
        raise RuntimeError(f"Linux Macondo shell missing or not executable: {MACONDO_SHELL}")
    if macondo_shell_executable(MACONDO) != MACONDO_SHELL:
        raise RuntimeError("panel did not resolve the frozen Linux Macondo executable")
    lex = get_cached_lexicon(default_lexicon_path())
    if lex.name.lower() != "nwl23":
        raise RuntimeError(f"default panel lexicon is {lex.name}, expected NWL23")
    _ensure_trie(lex)
    pilot = validate_seedless_pilot()
    configs = []
    for arm in ARMS:
        cfg = ARM_CONFIG[arm]
        agent = configured_agent(cfg["cached"], cfg["deadline"], cfg["reserve"],
                                 cfg["allocator"], cfg["candidates"], cfg["trials"],
                                 adaptive=cfg["adaptive"])
        observed = (agent.search_cached_equity_rank_keys, agent.total_decision_deadline_ms,
                    agent.search_decision_deadline_reserve_ms, agent.search_depth2_allocator,
                        agent.candidates, agent.trials, agent.search_parallel_rollouts,
                        agent.adaptive_late_game_depth)
        expected = (cfg["cached"], cfg["deadline"], cfg["reserve"], cfg["allocator"],
                    cfg["candidates"], cfg["trials"], True, cfg["adaptive"])
        if observed != expected:
            raise RuntimeError(f"SearchAgent settings mismatch for {arm}: {observed} != {expected}")
        configs.append({"arm": arm, "cached_equity_rank_keys": cfg["cached"],
                        "allocator": cfg["allocator"], "deadline_ms": cfg["deadline"],
                        "reserve_ms": cfg["reserve"],
                        "candidate_width_per_ranking": cfg["candidates"],
                        "max_root_candidates": min(2 * cfg["candidates"], MAX_ROOTS),
                        "trials_per_actual_root": cfg["trials"],
                        "parallel_rollouts": True, "effective_parallel_workers": 4,
                        "adaptive_late_game_depth": cfg["adaptive"],
                        "adaptive_late_game_depth_plies": 6,
                        "max_root_trials_per_decision": min(2 * cfg["candidates"], MAX_ROOTS) * cfg["trials"]})
    if not all(path.is_file() for path in (LEXICON, KWG, KLV2)):
        raise RuntimeError("NWL23 assets required by the frozen panel are missing")
    if shutil.disk_usage(EXPERIMENTS).free < 5 * 1024**3:
        raise RuntimeError("less than 5 GiB free for two-arm raw traces")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    seed_error = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if seed_error:
        raise RuntimeError(seed_error)
    return {"experiment_id": "M-914", "preflight_pass": True,
            "game_invocations": 0, "seed_consumed": False, "source_freeze_valid": True,
            "lexicon": lex.name, "lexicon_word_count": len(lex), "arms": configs,
            "search_rack_telemetry": True, "public_view_telemetry": True,
            "native_decision_diagnostics": True, "macondo_shell": str(MACONDO_SHELL),
            "cgp_helper": str(HELPER), "source_freeze_sha256": sha256(FREEZE),
            "parallel_cli_choice_verified": True,
            "six_ply_seedless_pilot": pilot,
            "reservation_status": json.loads(RESERVATION.read_text())["status"]}


def panel_command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    cfg = ARM_CONFIG[arm]
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    cmd = [sys.executable, str(PANEL), "--base-seed", str(seed), "--games", "2",
           "--seat-swap-pairs", "--preserve-agent-racks", "--macondo-dir", str(MACONDO),
           "--macondo-opponent", "macondo-simming", "--experiment-id", f"M-914-{arm}",
           "--search-candidates", str(cfg["candidates"]), "--search-trials", str(cfg["trials"]),
           "--search-depth2-allocator", cfg["allocator"], "--search-rollout-depth", "2",
           "--search-rollout-depth-ms-cap", "6000", "--search-parallel-rollouts",
           "--search-adaptive-late-game-depth-plies", "6",
           "--search-candidate-pool", "equity_score_union",
           "--search-depth2-objective", "spread", "--search-exact-endgame-tile-threshold", "6",
           "--search-warmup-native", "--search-decision-diagnostics",
           "--include-search-rack-in-turns", "--include-search-public-views-in-turns",
           "--json-out", str(arm_dir / "panel.json"), "--turn-jsonl-out", str(arm_dir / "turns.jsonl")]
    if cfg["adaptive"]:
        cmd.append("--search-adaptive-late-game-depth")
    if cfg["deadline"] is not None:
        cmd.extend(("--search-total-decision-deadline-ms", str(cfg["deadline"])))
    if cfg["reserve"]:
        cmd.extend(("--search-decision-deadline-reserve-ms", str(cfg["reserve"])))
    if not cfg["cached"]:
        cmd.append("--search-recompute-equity-for-rank-comparisons")
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": MASTER_SEED, "MITSAKE_NWL23_KLV2_PATH": str(KLV2),
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M914",
                "GOMAXPROCS": "4", "MITSAKE_SEARCH_PARALLEL_WORKERS": "4"})
    env.pop("MACONDO_BOT_SEED", None)
    env.pop("MACONDO_BOT_DECISION_TIMEOUT_SEC", None)
    env.pop("MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC", None)
    env["MITSAKE_MACONDO_HELPER_TRACE_JSONL"] = str(arm_dir / "helper_trace.jsonl")
    return cmd, env


def check_arm(arm_dir: Path, seed: int, arm: str) -> dict:
    cfg = ARM_CONFIG[arm]
    panel = json.loads((arm_dir / "panel.json").read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in (arm_dir / "turns.jsonl").read_text(encoding="utf-8").splitlines() if line]
    traces = [json.loads(line) for line in (arm_dir / "helper_trace.jsonl").read_text(encoding="utf-8").splitlines() if line]
    expected_helpers = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    search_turns = [row for row in turns if row.get("agent_id") == "search"]
    process_record_path = arm_dir / "process_record.json"
    outcomes_ok = (
        panel.get("experiment_id") == f"M-914-{arm}" and panel.get("seed") == seed
        and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M914"
        and panel.get("scheduled_games") == 2 and panel.get("games") == 2
        and panel.get("truncated_games") == 0 and len(panel.get("games_detail", [])) == 2
        and sorted(game.get("agent_a_starts") for game in panel["games_detail"]) == [False, True]
        and all(not game.get("truncated") and game.get("end_reason") != "turn_limit"
                and game.get("seed") == seed for game in panel["games_detail"])
        and panel.get("preserve_agent_racks") is True and panel.get("seat_swap_pairs") is True
        and panel.get("candidates") == cfg["candidates"] and panel.get("trials") == cfg["trials"]
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_total_decision_deadline_ms") == cfg["deadline"]
        and panel.get("search_decision_deadline_reserve_ms") == cfg["reserve"]
        and panel.get("search_cached_equity_rank_keys") is cfg["cached"]
        and panel.get("search_depth2_allocator") == cfg["allocator"]
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_depth2_objective") == "spread"
        and panel.get("search_parallel_rollouts") is True
        and panel.get("search_adaptive_late_game_depth") is cfg["adaptive"]
        and panel.get("search_adaptive_late_game_depth_plies") == 6
        and panel.get("search_parallel_root_policy") == "legacy_fixed"
        and panel.get("search_exact_endgame_tile_threshold") == 6
        and panel.get("turn_telemetry_includes_search_rack") is True
        and panel.get("turn_telemetry_includes_search_public_views") is True
        and panel.get("search_decision_diagnostics") is True
        and all(row.get("seed") == seed for row in turns)
        and expected_helpers == len(traces)
        and all(t.get("returncode") == 0 and t.get("timed_out") is False
                and t.get("cpu_limit_fired") is False and t.get("user_cpu_seconds", -1) >= 0
                and t.get("kernel_cpu_seconds", -1) >= 0 for t in traces)
        and len(search_turns) > 0
        and all(row.get("acting_rack_before") and row.get("public_view_before")
                and row.get("search_decision_diagnostics") for row in search_turns)
    )
    for row in search_turns:
        view = row.get("public_view_before") or {}
        trace = row.get("search_decision_diagnostics") or {}
        if sorted(view.get("rack", [])) != sorted(row.get("acting_rack_before", "")):
            outcomes_ok = False
            break
        if trace.get("selected_notation") != row.get("move_notation"):
            outcomes_ok = False
            break
        if trace.get("schema") == "exact-endgame-decision-v1":
            if (not isinstance(trace.get("exact_completed"), bool)
                or not isinstance(trace.get("exact_nodes"), int)
                or trace.get("exact_nodes", -1) < 0
                or not isinstance(trace.get("exact_elapsed_ms"), (int, float))
                or trace.get("exact_elapsed_ms", -1) < 0):
                outcomes_ok = False
                break
            continue
        if (trace.get("candidate_count") != len(trace.get("candidates", []))
            or trace.get("schema") != "native-depth2-root-work-v1"):
            outcomes_ok = False
            break
        unseen = int(view.get("bag_count", -1)) + int(view.get("opponent_rack_size", -1))
        expected_depth = 6 if cfg["adaptive"] and 9 <= unseen <= 14 else 2
        if (trace.get("tiles_unseen") != unseen
                or trace.get("rollout_depth_used") != expected_depth):
            outcomes_ok = False
            break
        if trace.get("candidate_count", 0) > MAX_ROOTS:
            outcomes_ok = False
            break
        if trace.get("selected_index") is not None and not (
            0 <= trace["selected_index"] < trace.get("candidate_count", 0)
        ):
            outcomes_ok = False
            break
        if trace.get("candidate_count", 0) and any(
            "mean_utility" not in candidate or "observed_trials" not in candidate
            or not isinstance(candidate.get("root_id"), str)
            for candidate in trace.get("candidates", [])
        ):
            outcomes_ok = False
            break
    first_by_game: dict[int, dict] = {}
    for row in turns:
        first_by_game.setdefault(int(row["game_index"]), row)
    if set(first_by_game) != {0, 1}:
        outcomes_ok = False
    first_search_state_by_game: dict[str, dict] = {}
    for row in search_turns:
        trace = row.get("search_decision_diagnostics") or {}
        if trace.get("decision_index") != 0:
            continue
        public_view = row.get("public_view_before") or {}
        state_hash = hashlib.sha256(
            json.dumps(public_view, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        first_search_state_by_game.setdefault(str(row["game_index"]), {
            "public_view_sha256": state_hash,
            "ordered_root_ids": [candidate.get("root_id") for candidate in trace.get("candidates", [])],
        })
    if set(first_search_state_by_game) != {"0", "1"}:
        outcomes_ok = False
    return {
        "integrity_pass": bool(outcomes_ok),
        "turn_rows": len(turns),
        "search_turns_with_rack_and_root_trace": len(search_turns),
        "expected_macondo_helper_calls": expected_helpers,
        "observed_macondo_helper_calls": len(traces),
        "successful_helper_calls": sum(t.get("returncode") == 0 for t in traces),
        "max_root_candidate_count": max(
            ((row.get("search_decision_diagnostics") or {}).get("candidate_count", 0)
             for row in search_turns
             if (row.get("search_decision_diagnostics") or {}).get("schema") == "native-depth2-root-work-v1"),
            default=0,
        ),
        "total_root_diagnostic_decisions": sum(
            (row.get("search_decision_diagnostics") or {}).get("schema") == "native-depth2-root-work-v1"
            for row in search_turns
        ),
        "first_search_state_by_game": first_search_state_by_game,
        "initial_state_fingerprints": {
            str(index): {key: row.get(key) for key in (
                "initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
                "initial_remaining_bag_fingerprint")}
            for index, row in sorted(first_by_game.items())},
        "panel_path": str(arm_dir / "panel.json"),
        "stdout_sha256": sha256(arm_dir / "stdout.log"),
        "stderr_sha256": sha256(arm_dir / "stderr.log"),
    }


def append_progress(row: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def execute() -> dict:
    verify_freeze()
    preflight_record = json.loads(PREFLIGHT.read_text(encoding="utf-8"))
    if (preflight_record.get("preflight_pass") is not True
        or preflight_record.get("source_freeze_sha256") != sha256(FREEZE)):
        raise RuntimeError("M914 preflight record missing or stale")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != list(SEEDS):
        raise RuntimeError("M914 seed reservation does not match frozen protocol")
    if DATA.exists() or PROGRESS.exists():
        raise RuntimeError("refusing to overwrite M914 run artifacts")
    DATA.mkdir(parents=True)
    reservation.update({"status": "IN_PROGRESS", "invoked_seeds": [],
                        "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    valid_clusters: list[dict] = []
    invoked: list[int] = []
    stop = "all clusters completed"
    orders = [ARMS[index:] + ARMS[:index] for index in range(len(ARMS))]
    for index, seed in enumerate(SEEDS):
        if time.monotonic() - started + CLUSTER_WALL_LIMIT > TOTAL_WALL_LIMIT:
            stop = "total wall bound would be exceeded by next cluster"
            break
        cluster = DATA / str(seed)
        cluster.mkdir(parents=False, exist_ok=False)
        invoked.append(seed)
        reservation["invoked_seeds"] = invoked
        RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
        order = orders[index % len(orders)]
        arm_rows: dict[str, dict] = {}
        cluster_started = time.monotonic()
        failed = False
        for arm in order:
            arm_dir = cluster / arm
            cmd, env = panel_command(seed, arm, cluster)
            (arm_dir / "command.json").write_text(json.dumps({
                "argv": cmd, "cwd": str(PACKAGE),
                "environment_sha256": hashlib.sha256(json.dumps({k: env[k] for k in sorted(env)
                    if k.startswith(("SCRABBLE_", "MACONDO_", "MITSAKE_", "EX043_", "GOMAXPROCS"))},
                    sort_keys=True).encode()).hexdigest(),
                "source_freeze_sha256": sha256(FREEZE), "experiment_id": f"M-914-{arm}",
                "seed": seed, "arm": arm,
            }, indent=2) + "\n", encoding="utf-8")
            arm_started = time.monotonic()
            panel_cpu = 0.0
            timed_out = False
            with (arm_dir / "stdout.log").open("w", encoding="utf-8") as stdout, \
                    (arm_dir / "stderr.log").open("w", encoding="utf-8") as stderr:
                process = subprocess.Popen(cmd, cwd=PACKAGE, env=env, stdout=stdout, stderr=stderr)
                parent = psutil.Process(process.pid)
                while process.poll() is None:
                    try:
                        times = parent.cpu_times()
                        panel_cpu = max(panel_cpu, times.user + times.system)
                    except psutil.Error:
                        pass
                    if time.monotonic() - arm_started >= ARM_WALL_LIMIT:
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
                try:
                    times = parent.cpu_times()
                    panel_cpu = max(panel_cpu, times.user + times.system)
                except psutil.Error:
                    pass
            elapsed = time.monotonic() - arm_started
            (arm_dir / "process_record.json").write_text(json.dumps({
                "return_code": return_code, "timed_out": timed_out,
                "elapsed_seconds": elapsed, "panel_process_cpu_seconds": panel_cpu,
                "arm_wall_limit_seconds": ARM_WALL_LIMIT,
            }, indent=2) + "\n", encoding="utf-8")
            try:
                record = check_arm(arm_dir, seed, arm)
            except Exception as exc:
                record = {"integrity_pass": False, "collector_error": repr(exc)}
            arm_rows[arm] = record
            if return_code != 0 or timed_out or record.get("integrity_pass") is not True:
                failed = True
                break
            if time.monotonic() - cluster_started >= CLUSTER_WALL_LIMIT:
                failed = True
                record["cluster_wall_limit_exceeded"] = True
                break
        pairing_ok = False
        common_root_state_count = 0
        initial_root_lists_match = False
        if len(arm_rows) == len(ARMS) and all(row.get("integrity_pass") for row in arm_rows.values()):
            reference = arm_rows[ARMS[0]]["initial_state_fingerprints"]
            pairing_ok = all(row["initial_state_fingerprints"] == reference
                             for row in (arm_rows[arm] for arm in ARMS[1:]))
            pairing_ok = pairing_ok and reference["0"] == reference["1"]
            control_states = arm_rows[ARMS[0]]["first_search_state_by_game"]
            treatment_states = arm_rows[ARMS[1]]["first_search_state_by_game"]
            initial_root_lists_match = True
            for game_index in ("0", "1"):
                control_state = control_states[game_index]
                treatment_state = treatment_states[game_index]
                if control_state["public_view_sha256"] == treatment_state["public_view_sha256"]:
                    common_root_state_count += 1
                    initial_root_lists_match &= (
                        control_state["ordered_root_ids"] == treatment_state["ordered_root_ids"]
                    )
            pairing_ok = pairing_ok and common_root_state_count >= 1 and initial_root_lists_match
        cluster_ok = not failed and len(arm_rows) == len(ARMS) and pairing_ok
        row = {"experiment_id": "M-914", "seed": seed,
               "status": "INTEGRITY_PASS" if cluster_ok else "INTEGRITY_STOP",
               "arm_order": order, "arms": arm_rows,
               "initial_state_pairing_valid": pairing_ok,
               "common_initial_root_states": common_root_state_count,
               "initial_root_lists_match": initial_root_lists_match,
               "elapsed_seconds": time.monotonic() - cluster_started, "integrity_only": True}
        append_progress(row)
        if cluster_ok:
            valid_clusters.append(row)
        else:
            stop = "first integrity failure; no outcome analysis"
            break
    complete = len(valid_clusters) == len(SEEDS)
    status = "COMPLETE_UNANALYZED" if complete else "RETIRED_STOP"
    reservation.update({
        "status": status,
        "closed_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "invoked_seeds": invoked,
        "uninvoked_seeds_retired": [seed for seed in SEEDS if seed not in invoked],
        "valid_clusters": len(valid_clusters),
        "stop_reason": stop,
        "outcome_analysis_performed": False,
    })
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    return {"experiment_id": "M-914", "status": status,
            "invoked_clusters": len(invoked), "valid_clusters": len(valid_clusters),
            "stop_reason": stop, "data_dir": str(DATA), "integrity_only": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze", action="store_true")
    group.add_argument("--preflight", action="store_true")
    group.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        if FREEZE.exists():
            raise SystemExit("refusing to overwrite M914 source freeze")
        if json.loads(RESERVATION.read_text())["status"] != "RESERVED_NOT_INVOKED":
            raise SystemExit("M914 reservation must be unused when freezing")
        EXPERIMENT.mkdir(parents=True, exist_ok=True)
        FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"source_freeze": str(FREEZE), "sha256": sha256(FREEZE)}, indent=2))
        return 0
    if args.preflight:
        if PREFLIGHT.exists():
            raise SystemExit("refusing to overwrite M914 preflight record")
        result = preflight()
        PREFLIGHT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0
    result = execute()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "COMPLETE_UNANALYZED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
